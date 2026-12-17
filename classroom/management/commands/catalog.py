from django.core.management.base import BaseCommand

from classroom.catalog import load, publish


class Command(BaseCommand):
    help = "Validate or import teacher content"

    def add_arguments(self, parser):
        parser.add_argument("--check", action="store_true")
        parser.add_argument("--path", default="courses")

    def handle(self, **opts):
        items = list(load(opts["path"]))
        if not opts["check"]:
            publish(opts["path"])
        self.stdout.write(f"{len(items)} exercises")
