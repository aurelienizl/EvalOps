"""One content contract for submissions and local reference tests."""

import base64
import hashlib
import json
import re
import secrets
from pathlib import Path

import yaml

SLUG = r"[a-z][a-z0-9]*(?:[-_][a-z0-9]+)*"
TAG = re.compile(rf"eval-({SLUG})-([1-9][0-9]{{0,8}})")
MAX_SIZE = 1024**2
MAX_FILES = 100


class InvalidSource(ValueError):
    pass


def valid_path(name):
    return len(name) <= 240 and all(
        part.lower() not in {".", "..", ".git"}
        and re.fullmatch(r"[a-zA-Z0-9_+. @-]+", part)
        for part in name.split("/")
    )


def sources(entries):
    files = {}
    length = 0
    for name, data in entries:
        length += len(data)
        if length > MAX_SIZE or len(files) >= MAX_FILES:
            raise InvalidSource("Limit of 100 files and 1 MiB exceeded.")
        if not valid_path(name):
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
    # Snapshot a seed for repeatable private generators without executing course code here.
    return {**recipe, "seed": secrets.token_hex(16)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def mapping(value, keys):
    require(isinstance(value, dict), "expected a mapping")
    unknown = value.keys() - set(keys.split())
    require(not unknown, f"unknown fields {unknown}")
    return value


def number(value, lower, upper):
    require(
        type(value) is int and lower <= value <= upper,
        f"expected integer {lower}..{upper}, got {value!r}",
    )


class CatalogLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        require(
            len(result) == len(node.value), f"duplicate YAML key at {node.start_mark}"
        )
        return result


def load(path):
    if path.is_symlink() or path.stat().st_size > MAX_SIZE:
        raise ValueError(f"Invalid course file {path}")
    return yaml.load(path.read_text(encoding="utf-8"), Loader=CatalogLoader)


def validate(recipe):
    entry = recipe["entrypoint"]
    require(
        isinstance(entry, str) and valid_path(entry) and entry.endswith((".py", ".sh")),
        "entrypoint must be a relative .py or .sh path inside tests/",
    )
    require("tests/" + entry in recipe["suite"], f"missing tests/{entry}")
    number(recipe["memory"], 32, 1024)
    number(recipe["seconds"], 1, 30)
    require(isinstance(recipe.get("settings", {}), dict), "settings must be a mapping")
    json.dumps(recipe, allow_nan=False)


def assets(directory, limit=MAX_SIZE):
    require(not directory.is_symlink(), f"invalid directory {directory}")
    result = {}
    if not directory.exists():
        return result
    require(directory.is_dir(), f"expected directory {directory}")
    for path in sorted(directory.rglob("*")):
        require(not path.is_symlink(), f"links are not allowed: {path}")
        if path.is_dir() or path.name == ".gitkeep" or "__pycache__" in path.parts:
            continue
        name = path.relative_to(directory).as_posix()
        require(path.is_file() and valid_path(name), f"invalid asset {name}")
        limit -= path.stat().st_size
        require(
            limit >= 0 and len(result) < 200,
            f"too many or too large files in {directory}",
        )
        result[name] = path.read_bytes()
    return result


def pack(files):
    return {
        path: base64.b64encode(body).decode("ascii") for path, body in files.items()
    }


def image_tag(context):
    require(
        not context.is_symlink() and (context / "Dockerfile").is_file(),
        f"missing {context}/Dockerfile",
    )
    digest = hashlib.sha256()
    for path in sorted(context.rglob("*")):
        require(not path.is_symlink(), f"invalid image context link {path}")
        digest.update(
            json.dumps(
                [
                    path.relative_to(context).as_posix(),
                    path.stat().st_mode,
                    path.stat().st_size if path.is_file() else 0,
                ]
            ).encode()
        )
        if path.is_file():
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(65536), b""):
                    digest.update(block)
        else:
            require(path.is_dir(), f"invalid file {path}")
    return "evalops-course:" + digest.hexdigest()


OPTIONS = "seconds memory settings"


def exercise(folder, course, shared, image):
    data = mapping(
        load(folder / "task.yml"),
        "title position workdir submissions difficulty entrypoint language image "
        + OPTIONS,
    )
    number(data["submissions"], 1, 2147483647)
    number(data["difficulty"], 1, 5)
    number(data["position"], 1, 2147483647)
    require(
        isinstance(data["title"], str) and 0 < len(data["title"]) <= 180,
        "invalid title",
    )
    language = data.get("language", course["language"])
    require(isinstance(language, str) and 0 < len(language) <= 80, "invalid language")
    tests = assets(folder / "tests")
    require("entrypoint" in data, "missing entrypoint")
    scripts = {**shared, **{"tests/" + p: b for p, b in tests.items()}}
    for path, body in scripts.items():
        if path.endswith(".py"):
            compile(body, path, "exec")
    defaults = mapping(course.get("defaults", {}), OPTIONS)
    recipe = {
        "memory": 128,
        "seconds": 2,
        "entrypoint": data["entrypoint"],
        **defaults,
        **{k: data[k] for k in OPTIONS.split() if k in data},
        "image": image(data["image"]),
        "workspace": pack(assets(folder / "workspace")),
        "suite": pack(scripts),
    }
    validate(recipe)
    subject = folder / "README.md"
    require(
        not subject.is_symlink() and subject.stat().st_size <= MAX_SIZE,
        "invalid subject",
    )
    return dict(
        title=data["title"],
        limit=data["submissions"],
        course=course["title"],
        difficulty=data["difficulty"],
        language=language,
        instructions=subject.read_text(encoding="utf-8"),
        workdir=data["workdir"],
        position=data["position"],
        recipe=recipe,
    )


def catalog(root=Path("courses"), *, images=None, documents=None):
    if images is None:
        images = {}
    tasks = {}
    workdirs = set()
    titles = set()
    for directory in sorted(root.iterdir()):
        if not directory.is_dir() or directory.name.startswith((".", "__")):
            continue
        require(
            not directory.is_symlink()
            and re.fullmatch(r"[A-Za-z0-9_-]+", directory.name),
            f"invalid course directory {directory}",
        )
        course = mapping(
            load(directory / "course.yml"), "title language defaults toolchain"
        )
        title = course["title"]
        require(
            isinstance(title, str)
            and 0 < len(title.strip()) <= 120
            and title not in titles,
            f"invalid or duplicate course {title}",
        )
        titles.add(title)
        # Share the installed compiler image and checks without copying a course.
        base = directory
        if "toolchain" in course:
            name = course["toolchain"]
            require(
                isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_-]+", name),
                "invalid toolchain directory",
            )
            base = root / name
            require(
                not base.is_symlink() and (base / "course.yml").is_file(),
                f"missing toolchain course {name}",
            )
        require(not (base / "images").is_symlink(), "invalid images folder")
        shared = {"shared/" + p: b for p, b in assets(base / "shared").items()}

        def resolve(name, base=base):
            require(re.fullmatch(r"[a-z][a-z0-9_-]*", name), "invalid image name")
            context = base / "images" / name
            if context not in images:
                images[context] = image_tag(context)
            return images[context]

        for folder in sorted(directory.iterdir()):
            if (
                not folder.is_dir()
                or folder.name in ("images", "shared", "__pycache__")
                or folder.name.startswith(".")
            ):
                continue
            try:
                require(not folder.is_symlink(), "invalid exercise folder")
                task = exercise(folder, course, shared, resolve)
                for key, used in ((folder.name, tasks), (task["workdir"], workdirs)):
                    require(
                        re.fullmatch(SLUG, key) and len(key) <= 50 and key not in used,
                        f"invalid or duplicate slug or workdir {key}",
                    )
                workdirs.add(task["workdir"])
                tasks[folder.name] = task
                docs = assets(folder / "documents", 20 * MAX_SIZE)
                if documents is not None:
                    documents[folder.name] = docs
            except (
                KeyError,
                TypeError,
                ValueError,
                OSError,
                SyntaxError,
                yaml.YAMLError,
            ) as exc:
                raise ValueError(f"{folder}: {exc}") from exc
    require(tasks, "No exercises found")
    return tasks
