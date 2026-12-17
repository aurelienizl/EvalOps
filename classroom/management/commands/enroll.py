import csv
import re
from getpass import getpass

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError

from classroom.forge import provision
from classroom.models import Repository


class Command(BaseCommand):
    help = "Enroll a student or import a username,password CSV. Repeat to publish missing folders."

    def add_arguments(self, parser):
        group = parser.add_mutually_exclusive_group(required=True)
        group.add_argument("--student")
        group.add_argument("--csv")
        group.add_argument("--sync", action="store_true")

    def handle(self, **opts):
        if opts["sync"]:
            for repo in Repository.objects.all():
                provision(repo)
            return
        if opts["student"]:
            self.enroll(opts["student"])
        else:
            with open(opts["csv"]) as handle:
                for row in csv.DictReader(handle):
                    self.enroll(row["username"], row["password"])

    def enroll(self, name, password=None):
        if not re.fullmatch("[a-z][a-z0-9-]{1,39}", name):
            raise CommandError("Use a lowercase Git username")
        user = User.objects.filter(username=name).first()
        if not user:
            password = password or getpass("Initial password: ")
            validate_password(password, User(username=name))
            user = User.objects.create_user(name, password=password)
        if user.is_staff:
            raise CommandError("Staff cannot enroll")
        repo, _ = Repository.objects.get_or_create(user=user, defaults={"name": name})
        provision(repo)
        self.stdout.write("Ready: " + name)
