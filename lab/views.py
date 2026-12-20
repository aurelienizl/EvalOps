import csv
import io
import shlex
import subprocess

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, connection, transaction
from django.db.models import Max, Prefetch
from django.http import FileResponse, HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from markdown_it import MarkdownIt

from . import quota
from .models import Attempt, Document, Run, Task, Workspace
from .navigation import courses
from .repository import install_key, write_tree


def health(request):
    with connection.cursor() as c:
        c.execute("SELECT 1 FROM lab_run LIMIT 1")
    return HttpResponse("ok")


def history(request):
    qs = (
        Attempt.objects.select_related("workspace")
        .only("pk", "tag", "received", "error", "workspace__name", "task_id")
        .order_by("-id")
        .prefetch_related(Prefetch("runs", queryset=Run.objects.defer("checks")))
    )
    if not request.user.is_staff:
        return qs.filter(workspace__owner=request.user)
    name = request.GET.get("student")
    return qs.filter(workspace__name=name) if name else qs


def overview(user, tasks):
    students = Workspace.objects.order_by("name")
    if not user.is_staff:
        students = students.filter(owner=user)
    results = (
        Run.objects.filter(
            status="done", attempt__workspace__in=students, attempt__task__in=tasks
        )
        .order_by()
        .values_list("attempt__workspace_id", "attempt__task_id")
        .annotate(best=Max("score"))
    )
    grades = {(student, task): score for student, task, score in results}
    rows = list(students)
    for row in rows:
        row.cells = [(task, grades.get((row.pk, task.pk))) for task in tasks]
        row.solved = sum(score == 100 for _, score in row.cells)
    return rows


@login_required
def home(request):
    course = courses(request)["course"]
    if (
        not request.headers.get("HX-Request")
        and request.session.get("course") != course
    ):
        request.session["course"] = course
    latest = history(request).filter(task__published=True, task__course=course)[:30]
    if request.headers.get("HX-Request"):
        return render(request, "activity.html", {"attempts": latest})
    tasks = list(
        Task.objects.filter(published=True, course=course).defer(
            "instructions", "recipe"
        )
    )
    rows = overview(request.user, tasks)
    if request.user.is_staff and "export" in request.GET:
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="evalops-grades.csv"'
        writer = csv.writer(response)
        writer.writerow(["Student", *[t.slug for t in tasks]])
        for row in rows:
            writer.writerow([row.name, *[score for _, score in row.cells]])
        return response
    return render(
        request,
        "home.html",
        {
            "tasks": tasks,
            "rows": rows,
            "student": rows[0] if rows else None,
            "attempts": latest,
        },
    )


def git_uri(ws):
    return f"ssh://git@{settings.DOMAIN}:{settings.GIT_PORT}/students/{ws.name}.git"


markdown = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])


@login_required
def exercise(request, slug):
    task = get_object_or_404(Task, pk=slug, published=True)
    items = history(request).filter(task=task)
    ws = None
    if not request.user.is_staff:
        ws = get_object_or_404(Workspace, owner=request.user)
    elif request.GET.get("student"):
        ws = get_object_or_404(Workspace, name=request.GET["student"])
    context = {
        "task": task,
        "ws": ws,
        "uri": git_uri(ws) if ws else None,
        "attempts": items,
        "remaining": max(task.limit - quota.used(ws, task), 0) if ws else None,
        "closed": task.closes and task.closes < timezone.now(),
        "course": task.course,
    }
    if request.headers.get("HX-Request"):
        return render(request, "submissions.html", context)
    if request.session.get("course") != task.course:
        request.session["course"] = task.course
    context.update(
        documents=task.documents.only("pk", "path", "task_id"),
        subject=markdown.render(task.instructions),
        compile_command=shlex.join(task.recipe.get("flags", [])),
    )
    if request.user.is_staff:
        context["students"] = Workspace.objects.order_by("name").only("name")
    return render(request, "task.html", context)


@login_required
def document(request, slug, pk):
    doc = get_object_or_404(Document, pk=pk, task_id=slug, task__published=True)
    response = FileResponse(
        io.BytesIO(doc.body),
        as_attachment=True,
        filename=doc.path.split("/")[-1],
        content_type="application/octet-stream",
    )
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_POST
def reset_quota(request, slug, student):
    if not request.user.is_superuser:
        return HttpResponseForbidden()
    task = get_object_or_404(Task, pk=slug)
    ws = get_object_or_404(Workspace, name=student)
    quota.reset(request.user, ws, task)
    messages.success(
        request, f"{ws.name} has {task.limit} submissions available for {task.title}."
    )
    return redirect(reverse("exercise", args=[slug]) + f"?student={ws.name}")


@login_required
def report(request, pk):
    qs = Attempt.objects.select_related("workspace", "task").prefetch_related("runs")
    if not request.user.is_staff:
        qs = qs.filter(workspace__owner=request.user)
    item = get_object_or_404(qs, pk=pk)
    return render(
        request,
        "report.html",
        {
            "item": item,
            "course": item.task.course,
            "files": sorted(item.sources.items()),
        },
    )


@login_required
@require_POST
@transaction.atomic
def rerun(request, pk):
    if not request.user.is_staff:
        return HttpResponseForbidden()
    item = get_object_or_404(Attempt.objects.select_for_update(), pk=pk, error="")
    if not item.runs.filter(status__in=("waiting", "running")).exists():
        Run.objects.create(attempt=item)
    return redirect("report", pk)


@login_required
def workspace(request):
    ws = get_object_or_404(Workspace, owner=request.user)
    if request.method == "POST":
        key = request.POST.get("key", "").strip()
        if "remove" in request.POST:
            key = ""
        elif not key:
            messages.error(request, "Paste your public key.")
            return redirect("workspace")
        try:
            with transaction.atomic():
                install_key(ws, key)
        except (ValueError, IntegrityError):
            messages.error(request, "Invalid or already registered public key.")
        else:
            messages.success(request, "Access updated.")
        return redirect("workspace")
    url = git_uri(ws)
    return render(request, "workspace.html", {"ws": ws, "url": url})


@login_required
@require_POST
def restore(request):
    ws = get_object_or_404(Workspace, owner=request.user)
    task = files = None
    if "attempt" in request.POST:
        item = get_object_or_404(
            Attempt, workspace=ws, pk=request.POST["attempt"], error=""
        )
        task, files = item.task, item.sources
    elif "slug" in request.POST:
        task = get_object_or_404(Task, slug=request.POST["slug"], published=True)
    elif request.POST.get("confirm") != ws.name:
        messages.error(request, "Type your repository name to confirm.")
        return redirect("workspace")
    try:
        write_tree(ws, task, files)
    except subprocess.SubprocessError:
        messages.error(request, "Restore could not complete. Check main and try again.")
    else:
        messages.success(
            request,
            "Remote files restored. Synchronize your local copy before continuing.",
        )
    return redirect("home")
