"""Private Forgejo API and bare Git operations. Never check out student trees."""

import base64
import os
import subprocess
import tempfile
from contextlib import contextmanager

import requests
from django.conf import settings
from django.db import transaction

from .catalog import MAX_BYTES, valid_path
from .models import Exercise, Repository

OWNER = "classroom"


class InvalidSubmission(ValueError):
    pass


def api(method, path, **data):
    response = requests.request(
        method,
        settings.FORGE_URL + "/api/v1/" + path,
        json=data or None,
        auth=(OWNER, settings.FORGE_PASSWORD),
        timeout=12,
    )
    response.raise_for_status()
    if response.content:
        return response.json()


def repo_path(repo):
    return f"repos/{OWNER}/{repo.name}"


def provision(repo):
    path = repo_path(repo)
    if not repo.remote_id:
        try:
            remote = api("GET", path)
        except requests.HTTPError as error:
            if error.response.status_code != 404:
                raise
            remote = api(
                "POST",
                "user/repos",
                name=repo.name,
                private=True,
                auto_init=True,
                default_branch="main",
            )
        if not remote["private"]:
            raise ValueError("Expected private repository")
        repo.remote_id = remote["id"]
        repo.save(update_fields=["remote_id"])
    protections = path + "/branch_protections"
    if not any(rule["rule_name"] == "main" for rule in api("GET", protections)):
        api("POST", protections, rule_name="main", branch_name="main", enable_push=True)
    url = "http://web:8000/hook/"
    hooks = path + "/hooks"
    if not any(h["config"]["url"] == url for h in api("GET", hooks)):
        api(
            "POST",
            hooks,
            type="forgejo",
            active=True,
            events=["create"],
            config={"url": url, "secret": settings.HOOK_SECRET, "content_type": "json"},
        )
    restore(repo, missing_only=True)


@transaction.atomic
def change_key(user, key):
    repo = Repository.objects.select_for_update().get(user=user)
    path = repo_path(repo) + "/keys"
    if key == repo.public_key:
        return
    if key:
        new = api(
            "POST",
            path,
            title="student-" + os.urandom(6).hex(),
            key=key,
            read_only=False,
        )
    if repo.key_id:
        try:
            api("DELETE", path + "/" + str(repo.key_id))
        except requests.RequestException:
            if key:
                api("DELETE", path + "/" + str(new["id"]))
            raise
    repo.key_id = new["id"] if key else None
    repo.public_key = key
    repo.save()


@contextmanager
def git_repo(repo, tag=None):
    url = f"{settings.FORGE_URL}/{OWNER}/{repo.name}.git"
    token = base64.b64encode(f"{OWNER}:{settings.FORGE_PASSWORD}".encode()).decode()
    env = dict(
        os.environ,
        GIT_CONFIG_COUNT="1",
        GIT_CONFIG_KEY_0="http.extraHeader",
        GIT_CONFIG_VALUE_0="Authorization: Basic " + token,
        GIT_TERMINAL_PROMPT="0",
    )
    with tempfile.TemporaryDirectory() as directory:

        def git(*args, data=None):
            return subprocess.run(
                ["git", *args],
                cwd=directory,
                env=env,
                input=data,
                capture_output=True,
                timeout=25,
                check=True,
            ).stdout

        git("init", "--bare", "-b", "main")
        refs = ["refs/heads/main:refs/heads/main"]
        if tag:
            refs.append("refs/tags/" + tag + ":refs/tags/" + tag)
        git("fetch", "--no-tags", url, *refs)
        yield git, url


def snapshot(repo, tag, slug, expected=None):
    with git_repo(repo, tag) as (git, _):
        ref = "refs/tags/" + tag
        sha = git("rev-parse", ref + "^{commit}").decode().strip()
        if expected and expected not in (sha, git("rev-parse", ref).decode().strip()):
            raise InvalidSubmission("Tag target changed. Submit a new tag.")
        try:
            git("merge-base", "--is-ancestor", sha, "main")
        except subprocess.CalledProcessError as e:
            if e.returncode != 1:
                raise
            raise InvalidSubmission("Push the commit to main before tagging.") from e
        files = {}
        total = 0
        for line in git("ls-tree", "-rlz", sha, "--", slug + "/").split(b"\0"):
            if not line:
                continue
            info, name = line.split(b"\t", 1)
            mode, _kind, oid, size = info.split()
            name = name[len(slug) + 1 :].decode(errors="replace")
            if mode not in (b"100644", b"100755") or not valid_path(name):
                raise InvalidSubmission("Use regular files with simple filenames only.")
            total += int(size)
            if total > MAX_BYTES or len(files) >= 100:
                raise InvalidSubmission("Maximum 100 files and 1 MiB per exercise.")
            content = git("cat-file", "blob", oid)
            try:
                if b"\x00" in content:
                    raise InvalidSubmission("Only text files are supported.")
                files[name] = content.decode()
            except UnicodeError as e:
                raise InvalidSubmission("Expected UTF-8 files.") from e
        if not files:
            raise InvalidSubmission(f"Missing directory {slug}/")
        return sha, files


def restore(repo, exercise=None, files=None, missing_only=False):
    """Write a new commit, never force push. Refuse concurrent branch changes."""
    with git_repo(repo) as (git, url):
        if exercise or missing_only:
            git("read-tree", "main")
        if exercise:
            paths = git("ls-files", "-z", "--", exercise.slug)
            git(
                "update-index",
                "-z",
                "--index-info",
                data=b"".join(
                    b"0 " + b"0" * 40 + b"\t" + p + b"\0"
                    for p in paths.split(b"\0")
                    if p
                ),
            )
        existing = set(
            git("ls-tree", "--name-only", "main").decode(errors="replace").splitlines()
        )
        for ex in [exercise] if exercise else Exercise.objects.filter(published=True):
            if missing_only and ex.slug in existing:
                continue
            for name, text in (files or ex.starter).items():
                oid = git("hash-object", "-w", "--stdin", data=text.encode()).strip()
                git(
                    "update-index",
                    "--add",
                    "--cacheinfo",
                    "100644",
                    oid,
                    ex.slug + "/" + name,
                )
        tree = git("write-tree").strip()
        if tree == git("rev-parse", "main^{tree}").strip():
            return
        msg = (
            "Publish exercises"
            if missing_only
            else "Restore " + (exercise.slug if exercise else "course")
        )
        commit = (
            git(
                "-c",
                "user.name=EvalOps",
                "-c",
                "user.email=teacher@evalops.example",
                "commit-tree",
                tree,
                "-p",
                "main",
                "-m",
                msg,
            )
            .strip()
            .decode()
        )
        git("push", url, commit + ":refs/heads/main")
