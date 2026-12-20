import signal
from pathlib import Path
from threading import Event

from django.core.management.base import BaseCommand, CommandError
from django.db import close_old_connections

from grading.content import catalog
from grading.grader import check_solution
from lab.jobs import process


class Command(BaseCommand):
    help = "Run a grading worker"

    def add_arguments(self, p):
        p.add_argument("--once", action="store_true")
        p.add_argument("--check", nargs=2, metavar=("TASK", "DIRECTORY"))

    def handle(self, **opts):
        if opts["check"]:
            slug, folder = opts["check"]
            if check_solution(catalog()[slug], Path(folder)) != 100:
                raise CommandError("Reference solution failed")
            return
        stop = Event()
        signal.signal(signal.SIGTERM, lambda *_: stop.set())
        while not stop.is_set():
            close_old_connections()
            worked = process()
            if opts["once"]:
                break
            if not worked:
                stop.wait(1)
