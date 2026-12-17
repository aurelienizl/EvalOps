from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from classroom.catalog import MAX_BYTES, load, valid_path
from classroom.grading import grade


class Command(BaseCommand):
    help = "Grade local UTF-8 solution files against the catalog with the same Docker sandbox as the worker."

    def add_arguments(self, parser):
        parser.add_argument("slug")
        parser.add_argument("folder", type=Path)

    def handle(self, slug, folder, **opts):
        spec = dict(load("courses"))[slug]["spec"]
        files = {
            p.relative_to(folder).as_posix(): p.read_text()
            for p in folder.rglob("*")
            if p.is_file() and not p.is_symlink()
        }
        if (
            not files
            or len(files) > 100
            or not all(map(valid_path, files))
            or sum(len(s.encode()) for s in files.values()) > MAX_BYTES
        ):
            raise CommandError("Invalid solution directory.")
        score, results = grade(spec, files)
        for test in results:
            self.stdout.write(f"{test['name']} — {test['status']}")
        if score != 100:
            raise CommandError(f"Score {score}%")
        self.stdout.write("Score 100%")
