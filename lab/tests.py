import os
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.auth.models import User
from django.db import connections
from django.test import TestCase, TransactionTestCase
from django.utils.timezone import now

from . import repository as repos
from .content import InvalidSource, catalog, sources
from .difference import diff
from .grader import Result, assess
from .jobs import process, take
from .models import Attempt, Run, Task, Workspace


class Classroom(TestCase):
    @classmethod
    def setUpTestData(cls):
        for slug, fields in catalog().items():
            Task.objects.create(slug=slug, **fields)
        cls.task = Task.objects.get(pk="fibo")
        cls.alice = User.objects.create_user("alice")
        cls.bob = User.objects.create_user("bob")
        cls.teacher = User.objects.create_user("teacher", is_staff=True)
        cls.ws = Workspace.objects.create(owner=cls.alice, name="alice")
        Workspace.objects.create(owner=cls.bob, name="bob")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        context = self.settings(REPOS=Path(tmp.name))
        context.enable()
        self.addCleanup(context.disable)
        repos.provision(self.ws)
        self.initial = repos.git(self.ws, "rev-parse", "main").strip()
        self.original = {"main.c": "int main(void) {return 0;}"}
        repos.write_tree(self.ws, self.task, self.original)

    def test_initial_tree(self):
        self.assertEqual(
            repos.git(self.ws, "ls-tree", "-r", "--name-only", self.initial),
            b"README.md\n",
        )
        for task in Task.objects.all():
            self.assertEqual(task.language, "C")
            self.client.force_login(self.alice)
            page = self.client.get(f"/practice/{task.pk}/")
            self.assertContains(page, f"mkdir -p {task.workdir}")
            self.assertContains(
                page, "gcc -std=c99 -Wall -Wextra -Werror -pedantic main.c -o answer"
            )

    def test_workdir(self):
        self.task.workdir = "new-folder"
        self.task.save()
        self.assertTrue(self.submit().error)
        repos.write_tree(self.ws, self.task, self.original)
        self.assertEqual(self.submit(2).sources, self.original)

    def submit(self, n=1):
        tag = f"eval-fibo-{n}"
        repos.git(self.ws, "tag", tag)
        repos.ingest(self.ws, tag)
        return Attempt.objects.get(tag=tag)

    def test_exact_snapshot_and_idempotence(self):
        self.submit()
        repos.write_tree(self.ws, self.task, {"main.c": "/* changed */"})
        list(repos.reconcile(self.ws))
        repos.ingest(self.ws, "eval-fibo-1")
        self.assertEqual(Run.objects.count(), 1)
        self.assertEqual(Attempt.objects.get().sources, self.original)
        self.assertEqual(self.submit(2).sources, {"main.c": "/* changed */"})

    def test_recovery_uses_git_receipt_time(self):
        repos.git(self.ws, "tag", "eval-fibo-2")
        self.task.closes = now()
        self.task.save()
        with patch(
            "lab.repository.timezone.now",
            return_value=self.task.closes + timedelta(days=1),
        ):
            list(repos.reconcile(self.ws))
        self.assertFalse(Attempt.objects.get().error)
        self.task.closes = now() - timedelta(days=1)
        self.task.save()
        self.assertTrue(self.submit(3).error)

    def test_reset_and_publish(self):
        other = Task.objects.get(pk="hello")
        repos.write_tree(self.ws, other, {"work.txt": "preserved"})
        repos.write_tree(self.ws, self.task, {"main.c": "scratch"})
        repos.provision(self.ws)
        self.assertEqual(self.submit().sources, {"main.c": "scratch"})
        repos.write_tree(self.ws, self.task)
        self.assertTrue(self.submit(2).error)
        self.assertFalse(repos.git(self.ws, "ls-tree", "main", "--", "fibo"))
        self.assertEqual(
            repos.git(self.ws, "show", "main:hello/work.txt"), b"preserved"
        )
        repos.write_tree(self.ws)
        self.assertEqual(
            repos.git(self.ws, "ls-tree", "-r", "--name-only", "main"), b"README.md\n"
        )

    def test_quota_and_retry(self):
        self.task.limit = 1
        self.task.save()
        first = self.submit()
        self.assertTrue(self.submit(2).error)
        first.runs.update(status="failed")
        self.assertFalse(self.submit(3).error)

    def test_access(self):
        item = self.submit()
        url = f"/attempts/{item.pk}/"
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.post("/restore/", {"attempt": item.pk}).status_code, 404
        )
        self.assertEqual(self.client.post(url + "rerun/").status_code, 403)
        self.client.force_login(self.alice)
        self.assertNotContains(self.client.get(url), "12200160415121876738")
        self.assertNotContains(
            self.client.get("/practice/fibo/"), "12200160415121876738"
        )
        self.assertEqual(
            self.client.get("/?export=1")["Content-Type"], "text/html; charset=utf-8"
        )

    @patch("lab.jobs.assess", return_value=(100, []))
    def test_best_score(self, assess_mock):
        item = self.submit()
        process()
        self.client.force_login(self.teacher)
        self.client.post(f"/attempts/{item.pk}/rerun/")
        assess_mock.return_value = (50, [])
        process()
        self.assertContains(self.client.get("/?export=1"), "alice,,100")
        self.assertContains(self.client.get("/"), "100%")
        self.assertEqual(item.runs.count(), 2)

    def test_reclaim(self):
        self.submit()
        job = take()
        self.assertIsNone(take())
        Run.objects.update(started=now() - timedelta(hours=1))
        replacement = take()
        self.assertEqual(job.pk, replacement.pk)
        self.assertEqual(replacement.tries, 2)

    def test_sources(self):
        for path in ("../top", "/tmp/file", ".git/config", "x/../y", "bad\nname"):
            with self.assertRaises(InvalidSource):
                sources([(path, b"hello")])
        with self.assertRaises(InvalidSource):
            sources([("large", b"0" * 1048577)])

    def test_newlines(self):
        self.assertIsNone(diff("a\n", "a\n"))
        self.assertEqual(diff("a\n", "a")["expected"]["change"], r"\n")
        self.assertEqual(diff("a\n", "a\r\n")["received"]["change"], r"\r")
        self.assertEqual(diff("a\n", "a\n\n")["line"], 2)
        self.assertEqual(diff("", "\t ")["received"]["change"], r"\t␠")

    @patch(
        "lab.grader.execute", return_value=Result(output="ok", diagnostic="sensitive")
    )
    def test_minimal_feedback(self, execute):
        item = self.submit()
        recipe = {
            "cases": [
                {
                    "name": "Formatting",
                    "stdin": "secret",
                    "stdout": "ok\nprivate line\n",
                }
            ]
        }
        score, checks = assess(recipe, item.sources)
        self.assertEqual(score, 0)
        item.runs.update(status="done", score=score, checks=checks)
        self.client.force_login(self.alice)
        page = self.client.get(f"/attempts/{item.pk}/")
        self.assertContains(page, r"<mark>\n</mark>")
        for hidden in ["secret", "private line", "sensitive"]:
            self.assertNotContains(page, hidden)
        self.assertNotIn("generate", item.recipe["cases"][-1])
        self.assertTrue(item.recipe["cases"][-1]["stdin"])


@skipUnless(
    os.environ.get("LAB_BURST") == "yes", "requires a Docker worker and PostgreSQL"
)
class Burst(TransactionTestCase):
    def test_thirty(self):
        task = Task.objects.create(slug="hello", **catalog()["hello"])
        body = '#include <stdio.h>\nint main(void){ puts("Hello, World!"); }'
        for i in range(30):
            name = f"user{i}"
            ws = Workspace.objects.create(
                name=name, owner=User.objects.create_user(name)
            )
            item = Attempt.objects.create(
                task=task,
                workspace=ws,
                tag="eval-hello-1",
                revision="a" * 40,
                recipe=task.recipe,
                sources={"main.c": body},
            )
            Run.objects.create(attempt=item)

        def drain():
            try:
                while process():
                    pass
            finally:
                connections.close_all()

        start = time.monotonic()
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(drain) for _ in range(2)]
            for job in jobs:
                job.result()
        print(f"30 C submissions, two workers: {time.monotonic() - start:.1f}s")
        self.assertEqual(
            Run.objects.filter(status="done", score=100, tries=1).count(), 30
        )
