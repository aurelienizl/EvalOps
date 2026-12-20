import logging
from datetime import timedelta

from django.db import transaction
from django.utils.timezone import now

from grading.grader import assess

from .models import Run

logger = logging.getLogger(__name__)
MAX_TRIES = 3


@transaction.atomic
def take():
    expired = Run.objects.filter(
        status="running", started__lt=now() - timedelta(minutes=40)
    )
    expired.filter(tries__gte=MAX_TRIES).update(status="failed", finished=now())
    expired.filter(tries__lt=MAX_TRIES).update(status="waiting")
    row = (
        Run.objects.select_for_update(skip_locked=True)
        .filter(status="waiting")
        .order_by("tries", "pk")
        .first()
    )
    if row:
        row.status = "running"
        row.started = now()
        row.tries += 1
        row.save(update_fields=["status", "started", "tries"])
    return row


def process():
    row = take()
    if not row:
        return False
    # Ignore late responses if a crashed worker's lease was already reassigned.
    owned = Run.objects.filter(pk=row.pk, status="running", tries=row.tries)
    try:
        score, report = assess(row.attempt.recipe, row.attempt.sources)
    except Exception:
        logger.exception("Grading interrupted for run %s", row.pk)
        if row.tries >= MAX_TRIES:
            owned.update(status="failed", finished=now())
        else:
            owned.update(status="waiting")
    else:
        owned.update(status="done", score=score, checks=report, finished=now())
    return True
