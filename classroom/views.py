import csv
import hmac
import json
import re
import subprocess

import requests
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.db.models import Max
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import forge
from .admission import accept
from .models import Evaluation, Exercise, Repository, Submission


def health(request):
    with connection.cursor() as c:
        c.execute("SELECT 1 FROM classroom_evaluation LIMIT 1")
    return HttpResponse("ok")


@csrf_exempt
@require_POST
def hook(request):
    if not settings.HOOK_SECRET:
        return HttpResponseForbidden()
    expected = hmac.digest(settings.HOOK_SECRET.encode(), request.body, "sha256").hex()
    if not hmac.compare_digest(
        expected, request.headers.get("X-Forgejo-Signature", "")
    ):
        return HttpResponseForbidden()
    data = json.loads(request.body)
    if data.get("ref_type") == "tag":
        repo = get_object_or_404(Repository, remote_id=data["repository"]["id"])
        accept(repo, data["ref"].removeprefix("refs/tags/"), data.get("sha"))
    return HttpResponse(status=204)


def visible(user):
    items = Submission.objects.select_related(
        "repository", "exercise"
    ).prefetch_related("runs")
    return items if user.is_staff else items.filter(repository__user=user)


def matrix(user):
    exercises = list(
        Exercise.objects.filter(published=True).defer("subject", "starter")
    )
    repos = (
        Repository.objects.all()
        if user.is_staff
        else Repository.objects.filter(user=user)
    )
    results = {}
    for rid, slug, score in (
        Evaluation.objects.filter(submission__repository__in=repos, state="completed")
        .order_by()
        .values_list("submission__repository_id", "submission__exercise_id")
        .annotate(best=Max("score"))
    ):
        results[rid, slug] = score
    rows = list(repos.order_by("name"))
    for repo in rows:
        repo.cells = [(ex, results.get((repo.id, ex.pk))) for ex in exercises]
        repo.solved = sum(s == 100 for _, s in repo.cells)
    return exercises, rows


@login_required
def home(request):
    exercises, rows = matrix(request.user)
    if request.user.is_staff and request.GET.get("csv"):
        response = HttpResponse(
            content_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="grades.csv"'},
        )
        writer = csv.writer(response)
        writer.writerow(["Student", *[e.slug for e in exercises]])
        for r in rows:
            writer.writerow([r.name, *[score for _, score in r.cells]])
        return response
    items = visible(request.user).defer(
        "files", "spec", "exercise__starter", "exercise__subject", "exercise__spec"
    )
    if request.user.is_staff and request.GET.get("student"):
        items = items.filter(repository__name=request.GET["student"])
    return render(
        request,
        "home.html",
        dict(
            exercises=exercises,
            rows=rows,
            repo=rows[0] if rows else None,
            items=items[:25],
        ),
    )


@login_required
def exercise(request, slug):
    ex = get_object_or_404(Exercise, slug=slug, published=True)
    items = visible(request.user).filter(exercise=ex).defer("files", "spec")
    if request.user.is_staff and request.GET.get("student"):
        items = items.filter(repository__name=request.GET["student"])
    nums = [int(s.rsplit("-", 1)[1]) for s in items.values_list("tag", flat=True)]
    return render(
        request,
        "exercise.html",
        dict(ex=ex, items=items, number=max(nums, default=0) + 1),
    )


@login_required
def submission(request, pk):
    item = get_object_or_404(visible(request.user), pk=pk)
    return render(
        request, "submission.html", dict(item=item, sources=sorted(item.files.items()))
    )


@login_required
@require_POST
def retry(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden()
    item = get_object_or_404(Submission, pk=pk, rejection="")
    if not item.runs.filter(state__in=["running", "queued"]).exists():
        Evaluation.objects.create(submission=item)
    return redirect("submission", pk)


@login_required
def account(request):
    repo = get_object_or_404(Repository, user=request.user)
    if request.method == "POST":
        key = request.POST.get("key", "").strip()
        if request.POST.get("remove"):
            key = ""
        elif len(key) > 4096 or not re.fullmatch(
            r"(ssh-ed25519|ssh-rsa|ecdsa-sha2-nistp256) [A-Za-z0-9+/=]+( [^\r\n]+)?",
            key,
        ):
            messages.error(request, "Paste an OpenSSH public key.")
            return redirect("account")
        try:
            forge.change_key(request.user, key)
        except requests.RequestException:
            messages.error(
                request,
                "Forgejo could not update that key. Check its format and try again.",
            )
        else:
            messages.success(request, "Repository access updated.")
        return redirect("account")
    return render(
        request,
        "account.html",
        dict(
            repo=repo,
            url=f"ssh://git@{settings.DOMAIN}:{settings.SSH_PORT}/classroom/{repo.name}.git",
        ),
    )


@login_required
@require_POST
def reset(request):
    repo = get_object_or_404(Repository, user=request.user)
    files = ex = None
    if request.POST.get("submission"):
        item = get_object_or_404(
            Submission, repository=repo, pk=request.POST["submission"], rejection=""
        )
        files, ex = item.files, item.exercise
    elif request.POST.get("exercise"):
        ex = get_object_or_404(Exercise, pk=request.POST["exercise"], published=True)
    elif request.POST.get("confirm") != repo.name:
        messages.error(request, "Type your repository name to confirm the reset.")
        return redirect("account")
    try:
        forge.restore(repo, ex, files)
    except subprocess.SubprocessError:
        messages.error(request, "Restore failed. Check main and retry.")
    else:
        messages.success(
            request, "Remote restored. Save local work, then run git pull --ff-only."
        )
    return redirect("home")
