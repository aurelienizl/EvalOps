import logging
import signal
import time
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import close_old_connections, transaction
from django.utils import timezone

from classroom.grading import grade
from classroom.models import Evaluation


def claim():
    with transaction.atomic():
        stale = Evaluation.objects.filter(
            state="running", started__lt=timezone.now() - timedelta(minutes=45)
        )
        stale.filter(tries__gte=3).update(state="failed", finished=timezone.now())
        stale.filter(tries__lt=3).update(state="queued")
        job = (
            Evaluation.objects.select_for_update(skip_locked=True)
            .filter(state="queued")
            .order_by("pk")
            .first()
        )
        if job:
            job.started = timezone.now()
            job.state = "running"
            job.tries += 1
            job.save()
        return job


def run_one():
    job = claim()
    if not job:
        return False
    current = Evaluation.objects.filter(pk=job.pk, tries=job.tries, state="running")
    try:
        score, report = grade(job.submission.spec, job.submission.files)
    except Exception:
        logging.exception("Evaluation %s failed", job.pk)
        if job.tries < 3:
            current.update(state="queued")
        else:
            current.update(state="failed", finished=timezone.now())
    else:
        current.update(
            state="completed", finished=timezone.now(), score=score, report=report
        )
    return True


class Command(BaseCommand):
    help = "Process evaluations. Run multiple replicas for parallel grading."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true")

    def handle(self, **opts):
        stopping = False

        def shutdown(*_):
            nonlocal stopping
            stopping = True

        signal.signal(signal.SIGTERM, shutdown)
        while not stopping:
            close_old_connections()
            worked = run_one()
            if opts["once"]:
                break
            if not worked:
                time.sleep(1)
