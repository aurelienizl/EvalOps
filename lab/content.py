"""One content contract for submissions and local reference tests."""

import re
from pathlib import Path

import yaml

from courses.generators import generate

SLUG = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
TAG = re.compile(rf"eval-({SLUG})-([1-9][0-9]{{0,8}})")
MAX_SIZE = 1024**2
MAX_FILES = 100


class InvalidSource(ValueError):
    pass


def sources(entries):
    files = {}
    length = 0
    for name, data in entries:
        length += len(data)
        if length > MAX_SIZE or len(files) >= MAX_FILES:
            raise InvalidSource("Limit of 100 files and 1 MiB exceeded.")
        if len(name) > 240 or any(
            part.lower() in {".", "..", ".git"}
            or not re.fullmatch(r"[a-zA-Z0-9_+. @-]+", part)
            for part in name.split("/")
        ):
            raise InvalidSource("Use plain filenames and regular files only.")
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise InvalidSource("Files must be UTF-8 text.") from exc
        if "\x00" in text:
            raise InvalidSource("Binary files are not allowed.")
        files[name] = text
    if not files:
        raise InvalidSource("Exercise folder missing or empty.")
    return files


def local(folder):
    for p in Path(folder).rglob("*"):
        if p.is_symlink():
            raise InvalidSource("Links are not supported.")
        if p.is_file():
            yield p.relative_to(folder).as_posix(), p.read_bytes()


def arguments(command):
    return isinstance(command, list) and all(
        isinstance(s, str) and "\x00" not in s for s in command
    )


def materialize(recipe):
    cases = []
    for template in recipe["cases"]:
        case = template.copy()
        if "generate" in case:
            case.update(generate(case.pop("generate")))
        cases.append(case)
    return {**recipe, "cases": cases}


def catalog(root=Path("courses")):
    profiles = yaml.safe_load((root / "languages.yml").read_text())
    tasks = {}
    folders = set()
    for file in sorted(root.glob("*/*/task.yml")):
        folder = file.parent
        name = folder.name
        data = yaml.safe_load(file.read_text())
        profile = profiles[data["language"]]
        cases = data["cases"]
        workdir = data["workdir"]
        if not (
            re.fullmatch(SLUG, name)
            and len(name) <= 50
            and name not in tasks
            and type(data.get("submissions")) is int
            and 1 <= data["submissions"] <= 2147483647
            and re.fullmatch(SLUG, workdir)
            and len(workdir) <= 50
            and workdir not in folders
            and re.fullmatch(r"[a-z0-9][a-z0-9:._/@-]+", profile["image"])
            and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", profile["entry"])
            and arguments(profile.get("build", []))
            and arguments(profile["run"])
            and profile["run"]
            and 32 <= profile["memory"] <= 1024
            and 1 <= profile["seconds"] <= 30
            and 1 <= len(cases) <= 20
        ):
            raise ValueError(f"Invalid task or profile: {file}")
        folders.add(workdir)
        for case in materialize(data)["cases"]:
            if not (
                arguments([case["name"], case.get("stdin", ""), case["stdout"]])
                and arguments(case.get("args", []))
                and isinstance(case.get("private", False), bool)
                and type(case.get("weight", 1)) is int
                and 1 <= case.get("weight", 1) <= 100
            ):
                raise ValueError(f"Invalid test in {file}")
        readme = (folder / "README.md").read_bytes()

        tasks[name] = dict(
            title=data["title"],
            limit=data["submissions"],
            section=folder.parent.name,
            language=data["language"],
            instructions=readme.decode(),
            workdir=workdir,
            position=data["position"],
            recipe={**profile, "cases": cases},
        )
    if not tasks:
        raise ValueError("No exercises found")
    return tasks
