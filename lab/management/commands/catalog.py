from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from lab.content import catalog
from lab.models import Task


class Command(BaseCommand):
    help = "Validate or import assignments without changing student repositories."

    def add_arguments(self, parser):
        parser.add_argument("--path", type=Path, default=Path("courses"))
        parser.add_argument("--check", action="store_true")
        parser.add_argument("--images", action="store_true")

    def handle(self, **opts):
        tasks = catalog(Path(opts["path"]))
        if opts["images"]:
            for image in sorted({v["recipe"]["image"] for v in tasks.values()}):
                print(image)
            return
        if not opts["check"]:
            with transaction.atomic():
                for slug, data in tasks.items():
                    Task.objects.update_or_create(slug=slug, defaults=data)
        print(f"{len(tasks)} tasks")
