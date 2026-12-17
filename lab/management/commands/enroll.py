import csv
import re
from getpass import getpass

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError

from lab.models import Workspace
from lab.repository import provision


class Command(BaseCommand):
    help = "Provision individual students or a username,password CSV"

    def add_arguments(self, p):
        g = p.add_mutually_exclusive_group(required=True)
        g.add_argument("--student")
        g.add_argument("--csv")

    def handle(self, **opts):
        if opts["student"]:
            self.create(opts["student"], None)
        else:
            with open(opts["csv"]) as f:
                for row in csv.DictReader(f):
                    self.create(row["username"], row["password"])

    def create(self, name, password):
        if not re.fullmatch("[a-z][a-z0-9-]{1,39}", name):
            raise CommandError("Invalid student name")
        user = User.objects.filter(username=name).first()
        if user is None:
            password = password or getpass("Initial password: ")
            validate_password(password, User(username=name))
            user = User.objects.create_user(name, password=password)
        if user.is_staff:
            raise CommandError("Staff and student accounts must be separate.")
        workspace, _ = Workspace.objects.get_or_create(
            owner=user, defaults={"name": name}
        )
        provision(workspace)
        print(f"Ready: {workspace}")
