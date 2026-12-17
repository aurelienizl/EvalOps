from django.core.management.base import BaseCommand

from lab.models import Workspace
from lab.repository import reconcile


class Command(BaseCommand):
    help = "Process any missed Git receipts after an interruption"

    def handle(self, **options):
        for workspace in Workspace.objects.all():
            for message in reconcile(workspace):
                print(workspace, message)
