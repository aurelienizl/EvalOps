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

from grading.content import InvalidSource, catalog, sources
from grading.difference import diff

from . import repository as repos
from .jobs import process, take
from .models import Attempt, QuotaReset, Run, Task, Workspace


class Classroom(TestCase):
    @classmethod
    def setUpTestData(cls):
        for slug, fields in catalog().items():
            Task.objects.create(slug=slug, **fields)
        cls.task = Task.objects.get(pk="bit_rotation")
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
        self.client.force_login(self.alice)
        for task in Task.objects.all():
            page = self.client.get(f"/practice/{task.pk}/")
            self.assertContains(page, f"{task.workdir}/")
            self.assertContains(page, f"eval-{task.slug}-*")
            for command in ("mkdir -p", "git tag", "git push", "git clone"):
                self.assertNotContains(page, command)
            if task.language == "C":
                self.assertContains(
                    page,
                    "-std=c99 -pedantic -Werror -Wall -Wextra -Wvla",
                )
            else:
                self.assertContains(page, "main.py")
                self.assertNotContains(page, "Compiler flags")

    def test_courses(self):
        Task.objects.filter(pk="my_atoi").update(course="Other")
        self.submit()
        for user in (self.alice, self.teacher):
            self.client.force_login(user)
            page = self.client.get("/?course=Other")
            self.assertContains(
                page, '<a class="nav-link" href="/?course=C">C</a>', html=True
            )
            self.assertContains(
                page,
                '<a class="nav-link" href="/?course=Other" aria-current="true">Other</a>',
                html=True,
            )
            self.assertEqual(
                [t.pk for t in page.context["tasks"]],
                ["my_atoi"],
            )
            self.assertNotContains(page, "/practice/bit_rotation/")
            self.assertNotContains(page, "eval-bit_rotation-1")
            self.assertContains(self.client.get("/"), "/practice/my_atoi/")
            self.assertContains(
                self.client.get("/?course=C", HTTP_HX_REQUEST="true"),
                "eval-bit_rotation-1",
            )
            self.assertNotContains(
                self.client.get("/?course=Other", HTTP_HX_REQUEST="true"),
                "eval-bit_rotation-1",
            )
            self.client.get("/practice/bit_rotation/")
            self.assertNotContains(self.client.get("/"), "/practice/my_atoi/")
        csv = self.client.get("/?course=Other&export=1")
        self.assertContains(csv, "Student,my_atoi")
        self.assertNotContains(csv, "bit_rotation")
        Task.objects.filter(course="Other").update(published=False)
        self.assertEqual(self.client.get("/").context["courses"], ["C", "Christmas"])
        self.assertEqual(self.client.get("/?course=Other").context["course"], "C")

    def test_course_is_independent_of_language(self):
        Task.objects.filter(pk="stack").update(course="Data structures")
        self.client.force_login(self.alice)
        page = self.client.get("/?course=Data+structures")
        self.assertContains(page, "/practice/stack/")
        self.assertNotContains(page, "/practice/bit_rotation/")
        self.assertContains(page, "LEVEL 3")
        self.assertContains(self.client.get("/practice/stack/"), "Data%20structures")

    def test_admission_leaves_layout_to_entrypoint(self):
        repos.write_tree(self.ws, self.task, {"nonstandard.txt": "!"})
        item = self.submit()
        self.assertEqual(item.recipe["entrypoint"], "main.py")
        self.assertNotIn("files", item.recipe)
        self.assertEqual(item.runs.get().status, "waiting")

    def test_workdir(self):
        self.task.workdir = "new-folder"
        self.task.save()
        self.assertTrue(self.submit().error)
        repos.write_tree(self.ws, self.task, self.original)
        self.assertEqual(self.submit(2).sources, self.original)

    def submit(self, n=1):
        tag = f"eval-bit_rotation-{n}"
        repos.git(self.ws, "tag", tag)
        repos.ingest(self.ws, tag)
        return Attempt.objects.get(tag=tag)

    def test_exact_snapshot_and_idempotence(self):
        self.submit()
        repos.write_tree(self.ws, self.task, {"main.c": "/* changed */"})
        list(repos.reconcile(self.ws))
        repos.ingest(self.ws, "eval-bit_rotation-1")
        self.assertEqual(Run.objects.count(), 1)
        self.assertEqual(Attempt.objects.get().sources, self.original)
        self.assertEqual(self.submit(2).sources, {"main.c": "/* changed */"})

    def test_recovery_uses_git_receipt_time(self):
        repos.git(self.ws, "tag", "eval-bit_rotation-2")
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
        other = Task.objects.get(pk="binary_search")
        repos.write_tree(self.ws, other, {"work.txt": "preserved"})
        repos.write_tree(self.ws, self.task, {"main.c": "scratch"})
        repos.provision(self.ws)
        self.assertEqual(self.submit().sources, {"main.c": "scratch"})
        repos.write_tree(self.ws, self.task)
        self.assertTrue(self.submit(2).error)
        self.assertFalse(repos.git(self.ws, "ls-tree", "main", "--", "bit_rotation"))
        self.assertEqual(
            repos.git(self.ws, "show", "main:binary_search/work.txt"), b"preserved"
        )
        repos.write_tree(self.ws)
        self.assertEqual(
            repos.git(self.ws, "ls-tree", "-r", "--name-only", "main"), b"README.md\n"
        )

    def test_subject_and_sidebar(self):
        self.task.instructions = (
            "## Example\n\n**Bold** and `main.c`\n\n<script>alert(1)</script>"
        )
        self.task.save()
        self.client.force_login(self.alice)
        page = self.client.get("/practice/bit_rotation/?student=bob")
        self.assertContains(page, "<h2>Example</h2>")
        self.assertContains(page, "<strong>Bold</strong>")
        self.assertNotContains(page, "<script>alert")
        self.assertContains(page, "/students/alice.git")
        self.assertNotContains(page, "/students/bob.git")
        self.assertNotContains(page, "Reset quota")
        self.assertEqual(page.context["remaining"], self.task.limit)
        self.submit()
        partial = self.client.get("/practice/bit_rotation/", HTTP_HX_REQUEST="true")
        self.assertContains(partial, "eval-bit_rotation-1")
        self.assertContains(partial, "eval-bit_rotation-*")
        self.assertEqual(partial.context["remaining"], self.task.limit - 1)

    def test_admin_only_quota_reset(self):
        self.task.limit = 1
        self.task.save()
        first = self.submit()
        first.runs.update(status="done", score=100)
        self.assertTrue(self.submit(2).error)
        url = "/quota/bit_rotation/alice/reset/"
        for user in (self.alice, self.bob, self.teacher):
            self.client.force_login(user)
            self.assertEqual(self.client.post(url).status_code, 403)
        self.assertEqual(QuotaReset.objects.count(), 0)
        self.client.force_login(self.alice)
        self.client.post("/restore/", {"attempt": first.pk})
        self.assertContains(
            self.client.get("/practice/bit_rotation/"), "Quota exhausted"
        )
        admin = User.objects.create_user("admin", is_staff=True, is_superuser=True)
        self.client.force_login(admin)
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertContains(
            self.client.get("/practice/bit_rotation/?student=alice"),
            "Reset quota for alice",
        )
        page = self.client.post(url, follow=True)
        self.assertEqual(page.context["remaining"], 1)
        self.assertEqual(QuotaReset.objects.get().admin, admin)
        self.assertEqual(first.runs.get().score, 100)
        self.client.post(f"/attempts/{first.pk}/rerun/")
        self.assertFalse(self.submit(3).error)
        self.assertTrue(self.submit(4).error)
        self.assertEqual(Attempt.objects.count(), 4)

    def test_configured_limit(self):
        from shutil import copytree

        from django.core.management import call_command

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "New" / "bit_rotation"
            copytree("courses/c", folder.parent)
            (folder / "README.md").write_text("## A subject")
            task_yml = folder / "task.yml"
            raw = Path("courses/c/bit_rotation/task.yml").read_text()
            task_yml.write_text(raw.replace("submissions: 10", "submissions: 3"))
            call_command("catalog", path=tmp)
            self.task.refresh_from_db()
            self.assertEqual(self.task.limit, 3)
            for value in ("0", "-1", "'10'", "true", ""):
                task_yml.write_text(
                    raw.replace("submissions: 10", f"submissions: {value}")
                )
                with self.assertRaises(ValueError):
                    catalog(root)

    def test_document_access(self):
        from django.core.management import call_command

        call_command("catalog")
        task = Task.objects.get(pk="binary_search")
        doc = task.documents.get()
        url = f"/practice/binary_search/documents/{doc.pk}/"
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.alice)
        page = self.client.get("/practice/binary_search/")
        self.assertContains(page, url)
        self.assertNotContains(page, "tests/main.py")
        response = self.client.get(url)
        self.assertIn("attachment", response["Content-Disposition"])
        self.assertEqual(
            b"".join(response.streaming_content),
            Path("courses/c/binary_search/documents/.clang-format").read_bytes(),
        )
        self.assertEqual(
            self.client.get(url.replace("binary_search", "bit_rotation")).status_code,
            404,
        )
        task.published = False
        task.save()
        self.assertEqual(self.client.get(url).status_code, 404)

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
            self.client.get("/practice/bit_rotation/"), "12200160415121876738"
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

    def test_minimal_feedback(self):
        item = self.submit()
        score = 0
        checks = [
            dict(
                label="Formatting",
                warnings=["rol.c:2 [naming] Choose a clearer name."],
                errors=["rol.c:3 [format] <script>bad()</script>"],
                weight=1,
                passed=False,
                verdict="Different stdout",
                diff=diff("ok\nprivate line\n", "ok"),
            )
        ]
        item.runs.update(status="done", score=score, checks=checks)
        self.client.force_login(self.alice)
        page = self.client.get(f"/attempts/{item.pk}/")
        self.assertContains(page, r"<mark>\n</mark>")
        self.assertContains(page, "Suggestions · no score penalty")
        self.assertContains(page, "rol.c:2 [naming]")
        self.assertContains(page, "rol.c:3 [format] &lt;script&gt;")
        self.assertNotContains(page, "<script>bad()</script>")
        for hidden in ["secret", "private line", "sensitive"]:
            self.assertNotContains(page, hidden)
        self.assertTrue(item.recipe["seed"])
        self.assertIn("tests/driver.c", item.recipe["suite"])
        self.assertNotEqual(item.recipe["seed"], self.submit(2).recipe["seed"])


@skipUnless(
    os.environ.get("LAB_BURST") == "yes", "requires a Docker worker and PostgreSQL"
)
class Burst(TransactionTestCase):
    def test_thirty(self):
        task = Task.objects.create(slug="bit_rotation", **catalog()["bit_rotation"])
        body = "unsigned char rol(unsigned char value, unsigned char roll)\n{\n    unsigned n = roll % 8;\n    return (value << n) | (value >> (8 - n));\n}\n"
        for i in range(30):
            name = f"user{i}"
            ws = Workspace.objects.create(
                name=name, owner=User.objects.create_user(name)
            )
            item = Attempt.objects.create(
                task=task,
                workspace=ws,
                tag="eval-bit_rotation-1",
                revision="a" * 40,
                recipe=task.recipe,
                sources={"rol.c": body},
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
