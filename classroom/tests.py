import hmac
import json
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.utils import timezone

from .admission import accept
from .catalog import publish, valid_path
from .grading import grade
from .management.commands.worker import claim, run_one
from .models import Evaluation, Exercise, Repository, Submission


@override_settings(HOOK_SECRET="test-hook")
class ClassroomTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        publish("courses")
        cls.alice = User.objects.create_user("alice")
        cls.bob = User.objects.create_user("bob")
        cls.teacher = User.objects.create_user("teacher", is_staff=True)
        cls.repo = Repository.objects.create(name="alice", user=cls.alice, remote_id=10)
        Repository.objects.create(name="bob", user=cls.bob, remote_id=20)
        cls.ex = Exercise.objects.get(pk="fibo")

    def setUp(self):
        mock = patch(
            "classroom.forge.snapshot",
            return_value=("a" * 40, {"main.py": "print(55)"}),
        )
        self.snapshot = mock.start()
        self.addCleanup(mock.stop)

    def test_signed_event_is_idempotent(self):
        data = json.dumps(
            dict(repository={"id": 10}, ref_type="tag", ref="eval-fibo-1")
        ).encode()

        def send(signature):
            return self.client.post(
                "/hook/",
                data,
                content_type="application/json",
                HTTP_X_FORGEJO_SIGNATURE=signature,
            )

        self.assertEqual(send("bad").status_code, 403)
        for _ in range(2):
            self.assertEqual(
                send(hmac.digest(b"test-hook", data, "sha256").hex()).status_code, 204
            )
        self.assertEqual(Evaluation.objects.count(), 1)
        self.assertEqual(self.snapshot.call_count, 1)

    def test_deadlines_and_quota(self):
        for tag in ("main", "eval-nope-1", "eval-fibo-0", "eval-fibo-../1"):
            self.assertIsNone(accept(self.repo, tag))
        self.ex.deadline = timezone.now() - timedelta(seconds=30)
        self.ex.attempts = 1
        self.ex.save()
        self.assertTrue(accept(self.repo, "eval-fibo-1").rejection)
        self.snapshot.assert_not_called()
        self.ex.deadline = None
        self.ex.save()
        accept(self.repo, "eval-fibo-2")
        self.assertTrue(accept(self.repo, "eval-fibo-3").rejection)
        Evaluation.objects.update(state="failed")
        self.assertFalse(accept(self.repo, "eval-fibo-4").rejection)

    def test_report_and_restore_permissions(self):
        item = accept(self.repo, "eval-fibo-1")
        url = f"/submission/{item.pk}/"
        self.client.force_login(self.bob)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.post("/reset/", {"submission": item.pk}).status_code, 404
        )
        self.assertEqual(self.client.post(url + "retry/").status_code, 403)
        self.client.force_login(self.alice)
        self.assertContains(self.client.get(url), "print(55)")
        self.assertNotContains(self.client.get(url), "10946")
        self.assertNotContains(self.client.get("/exercise/fibo/"), "10946")
        self.assertEqual(
            self.client.get("/?csv=1")["Content-Type"], "text/html; charset=utf-8"
        )
        with patch("classroom.forge.restore") as restore:
            self.client.post("/reset/", {"submission": item.pk})
            restore.assert_called_once_with(self.repo, self.ex, item.files)
            self.client.post("/reset/", {"confirm": "wrong"})
            self.assertEqual(restore.call_count, 1)

    @patch("classroom.management.commands.worker.grade", return_value=(100, []))
    def test_best_score_and_regrade(self, grader):
        item = accept(self.repo, "eval-fibo-1")
        Exercise.objects.filter(pk="fibo").update(spec={})
        self.assertTrue(run_one())
        grader.assert_called_once_with(item.spec, item.files)
        self.client.force_login(self.teacher)
        self.client.post(f"/submission/{item.id}/retry/")
        grader.return_value = (40, [])
        run_one()
        self.assertFalse(run_one())
        self.assertContains(self.client.get("/"), "100%")
        self.assertContains(self.client.get("/?csv=1"), "alice,100")
        self.assertEqual(Submission.objects.count(), 1)

    def test_stale_worker(self):
        accept(self.repo, "eval-fibo-1")
        first = claim()
        self.assertIsNone(claim())
        Evaluation.objects.update(started=timezone.now() - timedelta(hours=1))
        second = claim()
        self.assertEqual(first.pk, second.pk)
        self.assertGreater(second.tries, first.tries)

    @patch(
        "classroom.grading.sandbox",
        side_effect=[("", "0\n", ""), ("", "55\n", ""), ("", "oops", "private stderr")],
    )
    def test_weighted_hidden_results(self, sandbox):
        score, report = grade(self.ex.spec, {})
        self.assertEqual(score, 75)
        self.assertNotIn("private stderr", str(report))
        self.assertNotIn("10946", str(report))

    def test_paths(self):
        for path in (
            ".git/config",
            "/tmp/source",
            "file/../oops",
            "src/./hidden",
            "bad\nname",
        ):
            self.assertFalse(valid_path(path))
        self.assertTrue(valid_path("src/main.c"))
