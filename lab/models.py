from django.contrib.auth.models import User
from django.db import models
from django.utils.timezone import now


class Workspace(models.Model):
    owner = models.OneToOneField(User, on_delete=models.PROTECT)
    name = models.SlugField(unique=True)
    public_key = models.TextField(blank=True)
    fingerprint = models.CharField(max_length=100, null=True, unique=True)

    def __str__(self):
        return self.name


class Task(models.Model):
    slug = models.SlugField(primary_key=True)
    course = models.CharField(max_length=120)
    difficulty = models.PositiveSmallIntegerField(default=1)
    title = models.CharField(max_length=180)
    language = models.CharField(max_length=80)
    instructions = models.TextField()
    workdir = models.SlugField(unique=True)
    position = models.PositiveIntegerField()
    recipe = models.JSONField()
    published = models.BooleanField(default=True)
    closes = models.DateTimeField(null=True, blank=True)
    limit = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ("difficulty", "position", "slug")

    def __str__(self):
        return self.title


class Document(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="documents")
    path = models.CharField(max_length=240)
    body = models.BinaryField()

    class Meta:
        ordering = ("path",)
        constraints = [
            models.UniqueConstraint(fields=("task", "path"), name="unique_document")
        ]


class Attempt(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.PROTECT)
    task = models.ForeignKey(Task, on_delete=models.PROTECT)
    tag = models.CharField(max_length=100)
    revision = models.CharField(max_length=64)
    received = models.DateTimeField(default=now)
    error = models.TextField(blank=True)
    sources = models.JSONField(default=dict)
    recipe = models.JSONField(default=dict)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("workspace", "tag"), name="unique_request")
        ]


class Run(models.Model):
    attempt = models.ForeignKey(Attempt, related_name="runs", on_delete=models.PROTECT)
    status = models.CharField(max_length=12, default="waiting", db_index=True)
    tries = models.PositiveIntegerField(default=0)
    started = models.DateTimeField(null=True)
    finished = models.DateTimeField(null=True)
    score = models.PositiveSmallIntegerField(null=True)
    checks = models.JSONField(default=list)

    class Meta:
        ordering = ("-pk",)


class QuotaReset(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.PROTECT)
    task = models.ForeignKey(Task, on_delete=models.PROTECT)
    admin = models.ForeignKey(User, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)
    through = models.PositiveBigIntegerField()

    class Meta:
        indexes = [models.Index(fields=["workspace", "task", "-id"])]
