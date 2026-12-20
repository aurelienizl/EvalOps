"""Standalone contract and container checks. Run with python -m unittest discover -s tests."""

import shutil
import tempfile
import unittest
from pathlib import Path

from grading.content import catalog, materialize, pack, validate
from grading.grader import assess, compare
from grading.images import build_images
from grading.sandbox import Result

CORRECT = """#include "include/length.h"
size_t my_length(const char *text)
{
    size_t i = 0;
    while (text[i])
        i++;
    return i;
}
"""


class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        images = {}
        cls.recipe = materialize(
            catalog(Path("examples"), images=images)["length"]["recipe"]
        )
        catalog(images=images)
        build_images(images)
        cls.files = {"src/length.c": CORRECT, "include/length.h": "#error replace me\n"}

    def test_overlay(self):
        original = self.files.copy()
        score, rows = assess(self.recipe, self.files)
        self.assertEqual(score, 100, rows)
        self.assertEqual(self.files, original)
        self.assertEqual(len(rows), 5)

    def test_broken_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree("examples/functions", root / "functions")
            exercise = root / "functions" / "length"
            (exercise / "tests" / "main.py").write_text("def !")
            with self.assertRaises(ValueError):
                catalog(root)
            (exercise / "tests" / "main.py").unlink()
            with self.assertRaisesRegex(ValueError, "missing tests/main.py"):
                catalog(root)
            (exercise / "tests" / "main.py").write_text("pass")
            (exercise / "documents" / "link").symlink_to("../tests/main.py")
            with self.assertRaisesRegex(ValueError, "links"):
                catalog(root)

    def test_manifest(self):
        for files in ({"src/length.c": CORRECT}, {**self.files, "a.out": "junk"}):
            self.assertEqual(assess(self.recipe, files)[1][0]["label"], "File layout")
        for paths in (["../main.c"], ["src", "src/main.c"], ["a.c", "a.c"]):
            with self.assertRaises(ValueError):
                validate({**self.recipe, "files": paths})
        for case in ({"seconds": 0}, {"exit": "1"}, {"stderr": False}, {"timeot": 100}):
            with self.assertRaises(ValueError):
                validate(
                    {**self.recipe, "cases": [{"name": "bad", "stdout": "", **case}]}
                )

    def test_gates(self):
        for src, label in [
            (CORRECT + "\t\n", "Coding rules"),
            (CORRECT.replace("size_t i", "int unused; size_t i"), "Compilation"),
            (
                "#include <string.h>\n"
                + CORRECT.replace("return i;", "return strlen(text);"),
                "Forbidden functions",
            ),
        ]:
            score, rows = assess(self.recipe, {**self.files, "src/length.c": src})
            self.assertEqual(score, 0)
            self.assertEqual([r["label"] for r in rows], [label], rows)

    def test_custom_check(self):
        recipe = {
            **self.recipe,
            "check": ["python3", "-I", "style.py"],
            "workspace": {
                **self.recipe["workspace"],
                **pack({"style.py": b"raise SystemExit(1)"}),
            },
        }
        validate(recipe)
        score, rows = assess(recipe, self.files)
        self.assertEqual(score, 0)
        self.assertEqual(rows[0]["label"], "Coding rules")

    def test_custom_script(self):
        recipe = materialize(catalog()["rotate"]["recipe"])
        recipe.pop("files")
        recipe["settings"] = {"expected": 42}
        recipe["suite"] = pack(
            {
                "tests/main.py": b"""import evalops as lab
from helper import value
from shared_check import passed
lab.architecture(["main.py"])
result = lab.run(stdin=str(value))
lab.check("Computed result", passed(result, lab.settings["expected"]))
lab.test("Private suite inaccessible", stdin="probe", stdout="blocked\\n")
""",
                "tests/helper.py": b"value = 21",
                "shared/shared_check.py": b"def passed(result,n): return result.code==0 and int(result.stdout)==n",
            }
        )
        recipe["cases"] = []
        code = """data=input()
if data=='probe':
    try:
        open('/suite/tests/main.py')
    except PermissionError:
        print('blocked')
else:
    print(2*int(data))
"""
        score, rows = assess(recipe, {"main.py": code})
        self.assertEqual(score, 100, rows)
        self.assertEqual(len(rows), 2)

    def test_memory(self):
        for code in [
            "void *p = malloc(8); (void)p;",
            "char *p = malloc(1); p[1] = 2; free(p);",
        ]:
            src = "#include <stdlib.h>\n" + CORRECT.replace(
                "return i;", code + " return i;"
            )
            score, rows = assess(self.recipe, {**self.files, "src/length.c": src})
            self.assertEqual(rows[0]["verdict"], "Memory error or leak", rows)
            self.assertEqual(score, 0, rows)

    def test_timeout_and_streams(self):
        recipe = catalog()["rotate"]["recipe"]
        recipe["cases"] = [
            dict(name="hang", args=["hang"], seconds=1, stdout=""),
            dict(name="warning", args=["warn"], stdout="", stderr="warn\n", exit=3),
            dict(name="exit", args=["warn"], stdout="", stderr="warn\n"),
            dict(name="stderr", args=["warn"], stdout="", exit=3),
            dict(name="stdout", args=["ok"], stdout="test", private=True),
            dict(name="final", args=["ok"], stdout="ok\n", weight=3),
        ]
        code = """import sys
if sys.argv[1] == "hang":
    while True: pass
if sys.argv[1] == "warn":
    print("warn", file=sys.stderr)
    sys.exit(3)
print("ok")
"""
        score, rows = assess(recipe, {"main.py": code})
        self.assertEqual(score, 50, rows)
        self.assertEqual(
            [r["verdict"] for r in rows],
            [
                "Time limit or killed",
                "Passed",
                "Wrong exit code",
                "Different stderr",
                "Different stdout",
                "Passed",
            ],
        )
        self.assertNotIn("diff", rows[4])
        self.assertIn("diff", rows[3])

    def test_hidden_feedback(self):
        case = dict(name="hidden", stdout="", private=True)
        self.assertNotIn("diff", compare(case, Result(diagnostic="secret")))
