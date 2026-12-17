from django.core.management.base import BaseCommand
from django.db import transaction

from lab.content import catalog
from lab.models import Task, Workspace
from lab.repository import provision


class Command(BaseCommand):
    help = "Validate the catalog, import definitions and distribute new folders."

    def add_arguments(self, parser):
        parser.add_argument("--check", action="store_true")
        parser.add_argument("--images", action="store_true")

    def handle(self, **opts):
        tasks = catalog()
        if opts["images"]:
            for image in sorted({v["recipe"]["image"] for v in tasks.values()}):
                print(image)
            return
        if not opts["check"]:
            with transaction.atomic():
                for slug, data in tasks.items():
                    Task.objects.update_or_create(slug=slug, defaults=data)
            for ws in Workspace.objects.all():
                provision(ws)
        print(f"{len(tasks)} tasks")
