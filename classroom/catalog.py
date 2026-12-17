"""Only teacher-controlled content may define images, commands and tests."""

import re
from pathlib import Path

import yaml
from django.db import transaction

from .models import Exercise

SLUG = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
TAG = re.compile(rf"eval-({SLUG})-([1-9][0-9]{{0,8}})")
MAX_BYTES = 1024 * 1024


def valid_path(name):
    return len(name) <= 240 and all(
        re.fullmatch(r"[A-Za-z0-9_.+@ -]+", p) and p.lower() not in {".", "..", ".git"}
        for p in name.split("/")
    )


def load(root):
    root = Path(root)
    profiles = yaml.safe_load((root / "profiles.yaml").read_text())
    seen = set()
    for path in sorted(root.glob("*/*/exercise.yaml")):
        folder = path.parent
        slug = folder.name
        if not re.fullmatch(SLUG, slug) or len(slug) > 50 or slug in seen:
            raise ValueError(f"Invalid or repeated slug: {slug}")
        seen.add(slug)
        data = yaml.safe_load(path.read_text())
        profile = profiles[data["profile"]]
        spec = {**profile, "profile": data["profile"], "tests": data["tests"]}
        for key in ("build", "run"):
            if key == "build" and not spec.get(key):
                continue
            if (
                not isinstance(spec[key], list)
                or not spec[key]
                or not all(isinstance(s, str) for s in spec[key])
            ):
                raise ValueError(key)
        if (
            not re.fullmatch(r"[a-z0-9][a-z0-9./:@_-]+", spec["image"])
            or not 1 <= spec["timeout"] <= 30
            or not 32 <= spec["memory"] <= 1024
        ):
            raise ValueError(path)
        if not 1 <= len(spec["tests"]) <= 20:
            raise ValueError(path)
        for t in spec["tests"]:
            if (
                not all(
                    isinstance(x, str)
                    for x in (t["name"], t["output"], t.get("input", ""))
                )
                or not isinstance(t.get("points", 1), int)
                or not 1 <= t.get("points", 1) <= 100
            ):
                raise ValueError(path)
        subject = (folder / "subject.md").read_text()
        starter = {
            p.relative_to(folder / "starter").as_posix(): p.read_text()
            for p in (folder / "starter").rglob("*")
            if p.is_file()
        }
        starter["README.md"] = subject
        if (
            not all(map(valid_path, starter))
            or len(starter) > 100
            or sum(len(s.encode()) for s in starter.values()) > MAX_BYTES
        ):
            raise ValueError(path)
        yield (
            slug,
            dict(
                course=folder.parent.name,
                title=data["title"],
                spec=spec,
                starter=starter,
                subject=subject,
            ),
        )
    if not seen:
        raise ValueError("Empty catalog")


@transaction.atomic
def publish(root):
    for slug, fields in load(root):
        Exercise.objects.update_or_create(slug=slug, defaults=fields)
