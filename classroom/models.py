from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Repository(models.Model):
    user = models.OneToOneField(User, on_delete=models.PROTECT)
    name = models.SlugField(unique=True)
    remote_id = models.PositiveBigIntegerField(unique=True, null=True)
    key_id = models.PositiveBigIntegerField(null=True)
    public_key = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Exercise(models.Model):
    slug = models.SlugField(primary_key=True)
    title = models.CharField(max_length=150)
    course = models.CharField(max_length=120)
    subject = models.TextField()
    starter = models.JSONField()
    spec = models.JSONField()
    deadline = models.DateTimeField(blank=True, null=True)
    attempts = models.PositiveIntegerField(default=10)
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ["course", "slug"]

    def __str__(self):
        return self.title


class Submission(models.Model):
    repository = models.ForeignKey(Repository, on_delete=models.PROTECT)
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT)
    tag = models.CharField(max_length=120)
    sha = models.CharField(max_length=64)
    created = models.DateTimeField(default=timezone.now)
    files = models.JSONField(default=dict)
    spec = models.JSONField(default=dict)
    rejection = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["repository", "tag"], name="one_submission_per_tag"
            )
        ]
        ordering = ["-id"]


class Evaluation(models.Model):
    submission = models.ForeignKey(
        Submission, on_delete=models.PROTECT, related_name="runs"
    )
    state = models.CharField(max_length=12, default="queued", db_index=True)
    started = models.DateTimeField(null=True)
    finished = models.DateTimeField(null=True)
    tries = models.PositiveIntegerField(default=0)
    score = models.PositiveIntegerField(null=True)
    report = models.JSONField(default=list)

    class Meta:
        ordering = ["-id"]
