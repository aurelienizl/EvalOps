import signal
from pathlib import Path
from threading import Event

from django.core.management.base import BaseCommand, CommandError
from django.db import close_old_connections

from lab.content import catalog, local, materialize, sources
from lab.grader import assess
from lab.jobs import process


class Command(BaseCommand):
    help = "Run a worker or test a reference solution locally"

    def add_arguments(self, p):
        p.add_argument("--once", action="store_true")
        p.add_argument("--check", nargs=2, metavar=("TASK", "DIRECTORY"))

    def handle(self, **opts):
        if opts["check"]:
            slug, folder = opts["check"]
            score, rows = assess(
                materialize(catalog()[slug]["recipe"]), sources(local(Path(folder)))
            )
            for r in rows:
                print(r["label"], r["verdict"])
            if score != 100:
                raise CommandError(f"Score {score}%")
            print("Score 100%")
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
