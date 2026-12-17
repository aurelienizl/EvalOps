"""Bare Git plumbing. Student content is never checked out in the application."""

import os
import subprocess
import tempfile
from datetime import UTC, datetime

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .content import MAX_SIZE, TAG, InvalidSource, sources
from .models import Attempt, Run, Task, Workspace


def directory(workspace):
    return settings.REPOS / f"{workspace.pk}.git"


def git(workspace, *args, input=None, index=None):
    env = {
        "PATH": os.defpath,
        "LC_ALL": "C.UTF-8",
        "GIT_CONFIG_NOSYSTEM": "1",
        "HOME": "/nonexistent",
    }
    if index:
        env["GIT_INDEX_FILE"] = index
    return subprocess.run(
        ["git", *args],
        cwd=directory(workspace),
        env=env,
        input=input,
        capture_output=True,
        check=True,
        timeout=20,
    ).stdout


def provision(workspace):
    folder = directory(workspace)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not (folder / "HEAD").exists():
        git(workspace, "init", "--bare", "--initial-branch=main")
    for key, value in {
        "receive.denyNonFastForwards": "true",
        "receive.denyDeletes": "true",
        "receive.maxInputSize": "12m",
        "receive.fsckObjects": "true",
        "core.logAllRefUpdates": "always",
        "user.name": "EvalOps",
        "user.email": "teacher@evalops.invalid",
    }.items():
        git(workspace, "config", key, value)
    write_tree(workspace, publish=True)


def write_tree(workspace, task=None, files=None, publish=False):
    """Use a private index and compare-and-swap main to preserve concurrent pushes."""
    ref = "refs/heads/main"
    old = git(workspace, "for-each-ref", "--format=%(objectname)", ref).strip()
    with tempfile.TemporaryDirectory() as tmp:

        def cmd(*args, input=None):
            return git(workspace, *args, index=tmp + "/index", input=input)

        tasks = (
            [task]
            if task
            else Task.objects.filter(published=True).only("slug", "starter")
        )
        existing = set()
        records = []
        if old and (task or publish):
            cmd("read-tree", old)
            if task:
                paths = cmd("ls-files", "-z", "--", task.slug).split(b"\0")
                records.extend(b"0 " + b"0" * 40 + b"\t" + p for p in paths if p)
            else:
                existing = set(cmd("ls-tree", "-z", "--name-only", old).split(b"\0"))
        for item in tasks:
            if item.slug.encode() in existing:
                continue
            for name, text in (files or item.starter).items():
                oid = cmd("hash-object", "-w", "--stdin", input=text.encode()).strip()
                records.append(b"100644 " + oid + b"\t" + f"{item.pk}/{name}".encode())
        if records:
            cmd("update-index", "-z", "--index-info", input=b"\0".join(records) + b"\0")
        tree = cmd("write-tree").strip()
        if old and cmd("rev-parse", old + b"^{tree}").strip() == tree:
            return
        summary = (
            "Publish exercises"
            if publish
            else "Restore " + (task.slug if task else "all starter files")
        )
        parent = ["-p", old] if old else []
        commit = cmd("commit-tree", tree, *parent, "-m", summary).strip()
        cmd("update-ref", ref, commit, old or b"0" * 40)


def blobs(workspace, revision, slug):
    tree = git(workspace, "ls-tree", "-rlz", revision, "--", slug + "/")
    for record in tree.split(b"\0"):
        if not record:
            continue
        metadata, path = record.split(b"\t", 1)
        mode, _, oid, size = metadata.split()
        if mode not in (b"100644", b"100755") or int(size) > MAX_SIZE:
            raise InvalidSource("Submit regular text files of at most 1 MiB.")
        yield (
            path[len(slug) + 1 :].decode(errors="replace"),
            git(workspace, "cat-file", "blob", oid),
        )


def arrival(workspace, ref):
    # The server creates this immutable tag's reflog, including during an outage.
    log = directory(workspace) / "logs" / ref
    if not log.exists():
        return timezone.now()
    raw = log.read_bytes().split(b"\t", 1)[0].split()
    return datetime.fromtimestamp(int(raw[-2]), UTC)


def ingest(workspace, tag):
    match = TAG.fullmatch(tag)
    if not match or len(tag) > 70:
        return "Unrecognized tag"
    task = Task.objects.filter(pk=match[1], published=True).first()
    if not task:
        return "Unknown or unpublished exercise. Check the exercise slug."
    ref = "refs/tags/" + tag
    sha = git(workspace, "rev-parse", ref + "^{commit}").decode().strip()
    received = arrival(workspace, ref)
    reason = ""
    snapshot = {}
    if task.closes and received > task.closes:
        reason = "Deadline passed."
    else:
        try:
            git(workspace, "merge-base", "--is-ancestor", sha, "refs/heads/main")
            snapshot = sources(blobs(workspace, sha, task.pk))
        except InvalidSource as exc:
            reason = str(exc)
    with transaction.atomic():
        ws = Workspace.objects.select_for_update().get(pk=workspace.pk)
        previous = Attempt.objects.filter(workspace=ws)
        if previous.filter(tag=tag).exists():
            return "Tag already processed."
        if not ws.owner.is_active:
            reason = "Account disabled."
        used = (
            previous.filter(task=task, runs__status__in=("waiting", "running", "done"))
            .values("pk")
            .distinct()
            .count()
        )
        if not reason and used >= task.limit:
            reason = "Attempt limit reached."
        item = Attempt.objects.create(
            workspace=ws,
            task=task,
            tag=tag,
            revision=sha,
            received=received,
            error=reason,
            sources={} if reason else snapshot,
            recipe={} if reason else task.recipe,
        )
        if reason:
            return f"{tag} rejected: {reason}"
        Run.objects.create(attempt=item)
        return f"{tag} queued · attempt {used + 1}/{task.limit} · /attempts/{item.pk}/"


def reconcile(workspace):
    existing = set(workspace.attempt_set.values_list("tag", flat=True))
    for tag in git(workspace, "tag", "--list", "eval-*").decode().splitlines():
        if tag not in existing:
            yield ingest(workspace, tag)


def install_key(workspace, key):
    fields = key.strip().split()
    if not key:
        workspace.public_key = ""
        workspace.fingerprint = None
    else:
        if (
            len(fields) < 2
            or len(key) > 4096
            or fields[0] not in ("ssh-ed25519", "ssh-rsa", "ecdsa-sha2-nistp256")
        ):
            raise ValueError("Expected an OpenSSH public key.")
        workspace.public_key = " ".join(fields[:2])
        result = subprocess.run(
            ["ssh-keygen", "-lf", "-", "-E", "sha256"],
            input=workspace.public_key + "\n",
            text=True,
            capture_output=True,
            timeout=3,
        )
        if result.returncode:
            raise ValueError("Invalid public key")
        workspace.fingerprint = result.stdout.split()[1]
    workspace.save(update_fields=["public_key", "fingerprint"])
