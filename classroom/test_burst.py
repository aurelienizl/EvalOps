"""Opt-in real database and Docker queue exercise. Run only on a test host."""

import os
import time
from concurrent.futures import ThreadPoolExecutor
from unittest import skipUnless

from django.contrib.auth.models import User
from django.db import connections
from django.test import TransactionTestCase

from .catalog import publish
from .management.commands.worker import run_one
from .models import Evaluation, Exercise, Repository, Submission


def drain():
    try:
        while run_one():
            pass
    finally:
        connections.close_all()


@skipUnless(os.getenv("RUN_GRADING_BURST") == "yes", "requires PostgreSQL and Docker")
class GradingBurst(TransactionTestCase):
    def test_two_workers_thirty_students(self):
        publish("courses")
        exercise = Exercise.objects.get(pk="hello")
        source = '#include <stdio.h>\nint main(void){ char s[33]; if(scanf("%32s",s)==1) printf("Hello, %s!\\n",s); }'
        for i in range(30):
            name = f"student{i}"
            repo = Repository.objects.create(
                name=name, user=User.objects.create_user(name)
            )
            item = Submission.objects.create(
                repository=repo,
                exercise=exercise,
                tag="eval-hello-1",
                sha="a" * 40,
                files={"main.c": source},
                spec=exercise.spec,
            )
            Evaluation.objects.create(submission=item)
        start = time.monotonic()
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(drain) for _ in range(2)]
            for job in jobs:
                job.result()
        print(
            f"30 two-case C submissions, two workers: {time.monotonic() - start:.1f} s"
        )
        self.assertEqual(
            Evaluation.objects.filter(state="completed", tries=1, score=100).count(), 30
        )
