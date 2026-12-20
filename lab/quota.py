"""The SSH hook and UI share the same per-workspace quota calculation."""

from django.core.exceptions import PermissionDenied
from django.db import transaction

from .models import Attempt, QuotaReset, Workspace


def used(workspace, task):
    boundary = (
        QuotaReset.objects.filter(workspace=workspace, task=task)
        .order_by("-pk")
        .values_list("through", flat=True)
        .first()
    )
    return (
        Attempt.objects.filter(
            workspace=workspace,
            task=task,
            pk__gt=boundary or 0,
            runs__status__in=("waiting", "running", "done"),
        )
        .values("pk")
        .distinct()
        .count()
    )


@transaction.atomic
def reset(admin, workspace, task):
    if not admin.is_superuser:
        raise PermissionDenied
    # Serialize with admission. Rerunning older submissions never consumes fresh credit.
    locked = Workspace.objects.select_for_update().get(pk=workspace.pk)
    last = locked.attempt_set.filter(task=task).order_by("-pk").first()
    if last and used(locked, task):
        QuotaReset.objects.create(
            workspace=locked, task=task, admin=admin, through=last.pk
        )
