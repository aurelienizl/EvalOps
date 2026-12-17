from django.core.management.base import BaseCommand

from classroom.forge import change_key
from classroom.models import Repository


class Command(BaseCommand):
    help = "Revoke a student's SSH key and disable their web login, preserving grades"

    def add_arguments(self, parser):
        parser.add_argument("student")

    def handle(self, student, **opts):
        repo = Repository.objects.get(name=student)
        repo.user.is_active = False
        repo.user.save(update_fields=["is_active"])
        change_key(repo.user, "")
