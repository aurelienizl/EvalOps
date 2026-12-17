"""Recover missed tag creation deliveries. Never trust a student's commit date."""

from django.core.management.base import BaseCommand, CommandError

from classroom import forge
from classroom.admission import accept
from classroom.catalog import TAG
from classroom.models import Repository


class Command(BaseCommand):
    help = "Recover missed evaluation tags. Deadlines apply at recovery time."

    def handle(self, **opts):
        failures = []
        for repo in Repository.objects.filter(
            remote_id__isnull=False, user__is_active=True
        ):
            try:
                seen = set(repo.submission_set.values_list("tag", flat=True))
                page = 1
                while True:
                    tags = forge.api(
                        "GET", f"{forge.repo_path(repo)}/tags?limit=50&page={page}"
                    )
                    if not tags:
                        break
                    for tag in tags:
                        name = tag["name"]
                        if name not in seen and TAG.fullmatch(name):
                            item = accept(repo, name, tag["commit"]["sha"])
                            if item:
                                self.stdout.write(
                                    f"{repo}: {name} {item.rejection or 'queued'}"
                                )
                    if len(tags) < 50:
                        break
                    page += 1
            except Exception as exc:
                failures.append(f"{repo}: {exc}")
        if failures:
            raise CommandError("\n".join(failures))
