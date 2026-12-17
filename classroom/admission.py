from django.db import transaction
from django.utils import timezone

from . import forge
from .catalog import TAG
from .models import Evaluation, Exercise, Repository, Submission


def accept(repo, tag, expected=None):
    match = TAG.fullmatch(tag)
    if not match or len(tag) > 120 or not repo.user.is_active:
        return
    if Submission.objects.filter(repository=repo, tag=tag).exists():
        return
    received = timezone.now()
    ex = Exercise.objects.filter(pk=match[1], published=True).first()
    if not ex:
        return
    reason = ""
    files = {}
    sha = expected or ""
    if ex.deadline and received > ex.deadline:
        reason = "Deadline passed."
    else:
        try:
            sha, files = forge.snapshot(repo, tag, ex.slug, expected)
        except forge.InvalidSubmission as e:
            reason = str(e)
    with transaction.atomic():
        Repository.objects.select_for_update().get(pk=repo.pk)
        previous = Submission.objects.filter(repository=repo)
        if previous.filter(tag=tag).exists():
            return
        used = previous.filter(
            exercise=ex,
            rejection="",
            runs__state__in=["queued", "running", "completed"],
        ).distinct()
        if not reason and used.count() >= ex.attempts:
            reason = "No attempts remaining."
        item = Submission.objects.create(
            repository=repo,
            exercise=ex,
            tag=tag,
            sha=sha,
            created=received,
            files={} if reason else files,
            spec=ex.spec,
            rejection=reason,
        )
        if not reason:
            Evaluation.objects.create(submission=item)
        return item
