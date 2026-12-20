"""One content contract for submissions and local reference tests."""

import re
from pathlib import Path

import yaml

from .generators import generate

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
    paths = recipe["files"]
    require(
        arguments(paths) and paths and len(set(paths)) == len(paths),
        "expected unique file paths",
    )
    tree = dict.fromkeys(paths, "")
    tree.update(recipe["overlay"])
    sources((name, body.encode()) for name, body in tree.items())
    for name in tree:
        require(
            not any(p.as_posix() in tree for p in Path(name).parents),
            "file and directory conflict",
        )
    require(re.fullmatch(r"[a-z0-9][a-z0-9:._/@-]+", recipe["image"]), "invalid image")
    for key in ("run", "build", "flags", "check"):
        if key in recipe:
            require(
                arguments(recipe[key]) and recipe[key], f"invalid {key} argument list"
            )
    number(recipe["memory"], 32, 1024)
    number(recipe["seconds"], 1, 30)
    rules = mapping(recipe["rules"], "max_line_length no_tabs no_trailing_whitespace")
    for key, value in rules.items():
        if key == "max_line_length":
            number(value, 1, 1000)
        else:
            require(type(value) is bool, f"expected boolean for {key}")
    forbidden = recipe["forbidden"]
    require(
        arguments(forbidden)
        and all(re.fullmatch(r"[a-zA-Z_]\w*", x) for x in forbidden),
        "invalid forbidden functions",
    )
    if "compiler" in recipe:
        require(
            recipe["compiler"] == "gcc" and "flags" in recipe and "build" not in recipe,
            "invalid C profile",
        )
        require(
            any(f.endswith(".c") for f in tree) and "answer" not in tree,
            "expected C sources and reserved output answer",
        )
    else:
        require(
            not forbidden and "flags" not in recipe,
            "function checks and flags require the gcc profile",
        )
    cases = recipe["cases"]
    require(isinstance(cases, list) and 1 <= len(cases) <= 100, "expected 1..100 cases")
    for case in cases:
        mapping(
            case, "name args stdin stdout stderr exit seconds private weight generate"
        )
        if "generate" in case:
            require(
                not ({"stdin", "stdout"} & case.keys()),
                "generated tests supply stdin and stdout",
            )
    budget = 0
    for case in materialize(recipe)["cases"]:
        require(
            arguments(
                [
                    case["name"],
                    case.get("stdin", ""),
                    case["stdout"],
                    case.get("stderr", ""),
                ]
            )
            and case["name"],
            "expected text for name and streams",
        )
        require(arguments(case.get("args", [])), "expected argument list")
        require(type(case.get("private", False)) is bool, "expected boolean private")
        number(case.get("exit", 0), 0, 123)
        seconds = case.get("seconds", recipe["seconds"])
        number(seconds, 1, 30)
        budget += seconds
        require(budget <= 900, "total test time exceeds 15 minutes")
        number(case.get("weight", 1), 1, 100)
        require(
            max(len(case.get(k, "").encode()) for k in ("stdout", "stderr")) <= 32768,
            "expected stream exceeds output limit",
        )


def catalog(root=Path("courses")):
    profiles = load(root / "languages.yml")
    tasks = {}
    folders = set()
    titles = set()
    for file in root.glob("*/*/task.yml"):
        require(
            (file.parent.parent / "course.yml").is_file(), f"{file}: missing course.yml"
        )
    for path in sorted(root.glob("*/course.yml")):
        course = mapping(load(path), "title language")
        title = course["title"]
        require(
            isinstance(title, str)
            and 0 < len(title.strip()) <= 120
            and title not in titles,
            f"invalid or duplicate course {title}",
        )
        titles.add(title)
        require(
            isinstance(course["language"], str) and course["language"] in profiles,
            f"{path}: unknown language",
        )
        for file in sorted(path.parent.glob("*/task.yml")):
            folder = file.parent
            name = folder.name
            try:
                data = mapping(
                    load(file),
                    "title position workdir submissions difficulty files language forbidden rules check build run",
                )
                workdir = data["workdir"]
                for key, used in ((name, tasks), (workdir, folders)):
                    require(
                        re.fullmatch(SLUG, key) and len(key) <= 50 and key not in used,
                        f"invalid or duplicate slug or workdir {key}",
                    )
                folders.add(workdir)
                number(data["submissions"], 1, 2147483647)
                number(data["difficulty"], 1, 5)
                number(data["position"], 1, 2147483647)
                require(
                    isinstance(data["title"], str) and 0 < len(data["title"]) <= 180,
                    "invalid title",
                )
                language = data.get("language", course["language"])
                require(
                    isinstance(language, str) and 0 < len(language) <= 80,
                    "invalid language",
                )
                profile = mapping(
                    profiles[language],
                    "image compiler flags build run seconds memory rules check forbidden",
                )
                overlay = folder / "overlay"
                require(not overlay.is_symlink(), "invalid overlay")
                recipe = {
                    **profile,
                    "files": data["files"],
                    "cases": load(folder / "tests.yml"),
                    "overlay": sources(local(overlay)) if overlay.exists() else {},
                    "rules": {**profile.get("rules", {}), **data.get("rules", {})},
                    "forbidden": data.get("forbidden", profile.get("forbidden", [])),
                }
                for key in ("check", "build", "run"):
                    if key in data:
                        recipe[key] = data[key]
                validate(recipe)
                tasks[name] = dict(
                    title=data["title"],
                    limit=data["submissions"],
                    course=title,
                    difficulty=data["difficulty"],
                    language=language,
                    instructions=(folder / "README.md").read_text(encoding="utf-8"),
                    workdir=workdir,
                    position=data["position"],
                    recipe=recipe,
                )
            except (KeyError, TypeError, ValueError, OSError, yaml.YAMLError) as exc:
                raise ValueError(f"{folder}: {exc}") from exc
    require(tasks, "No exercises found")
    return tasks
