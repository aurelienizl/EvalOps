from pathlib import Path

import yaml
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from grading.content import catalog
from lab.models import Document, Task


class Command(BaseCommand):
    help = "Validate or import assignments without changing student repositories."

    def add_arguments(self, parser):
        parser.add_argument("--path", type=Path, default=Path("courses"))
        parser.add_argument("--check", action="store_true")
        parser.add_argument("--images", action="store_true")

    def handle(self, **opts):
        try:
            root = Path(opts["path"])
            documents, images = {}, {}
            tasks = catalog(root, images=images, documents=documents)
        except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as exc:
            raise CommandError(str(exc)) from exc
        if opts["images"]:
            for context, tag in images.items():
                print(tag, context.relative_to(root))
            return
        if not opts["check"]:
            with transaction.atomic():
                for slug, data in tasks.items():
                    task, _ = Task.objects.update_or_create(slug=slug, defaults=data)
                    docs = documents[slug]
                    task.documents.exclude(path__in=docs).delete()
                    for path, body in docs.items():
                        Document.objects.update_or_create(
                            task=task, path=path, defaults={"body": body}
                        )
        print(f"{len(tasks)} tasks")
