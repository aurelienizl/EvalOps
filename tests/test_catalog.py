"""Run every bundled C suite inside the same containers used by workers."""

import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from grading.content import catalog, local, materialize, sources
from grading.grader import assess
from grading.images import build_images

ROOT = Path("tests/reference")


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        images = {}
        cls.tasks = catalog(images=images)
        build_images(images)

    def grade(self, slug, files):
        return assess(materialize(self.tasks[slug]["recipe"]), files)

    def verify(self, slug):
        files = sources(local(ROOT / slug))
        score, rows = self.grade(slug, files)
        self.assertEqual(score, 100, rows)
        self.assertGreaterEqual(len(rows), 4)
        self.assertEqual(len({row["label"] for row in rows}), len(rows))
        # Keep a valid layout and formatting so the failure reaches runtime.
        broken = dict(files)
        for path, body in files.items():
            if path.endswith(".c"):
                broken[path] = body.replace(
                    "\n{\n", "\n{\n    volatile int *bad = 0;\n    *bad = 1;\n", 1
                )
        mark, failed = self.grade(slug, broken)
        self.assertLess(mark, 100)
        self.assertIn("Memory error or leak", [r["verdict"] for r in failed], failed)
        return len(rows)

    def test_examples(self):
        names = sorted(p.name for p in ROOT.iterdir() if p.is_dir())
        self.assertEqual(
            set(names),
            {name for name, task in self.tasks.items() if task["course"] == "C"},
        )
        with ThreadPoolExecutor(3) as pool:
            jobs = {n: pool.submit(self.verify, n) for n in names}
            for name, job in jobs.items():
                with self.subTest(exercise=name):
                    print(name, job.result(), flush=True)

    def test_layout_and_documents(self):
        course = Path("courses/c")
        fmt = (course / "shared/clang-format").read_bytes()

        def verify_layout(folder):
            task = course / folder.name
            documents = task / "documents"
            self.assertEqual((documents / ".clang-format").read_bytes(), fmt)
            for path in (task / "workspace").rglob("*"):
                if path.is_file() and not path.name.startswith("."):
                    public = documents / path.relative_to(task / "workspace")
                    self.assertEqual(public.read_bytes(), path.read_bytes())
            files = sources(local(folder))
            for invalid in [
                files | {"trash.o": "x"},
                {k: v for k, v in files.items() if not k.endswith(".c")}
                or {"Makefile": "all:"},
            ]:
                score, rows = self.grade(folder.name, invalid)
                self.assertEqual(score, 0)
                self.assertEqual(rows[0]["label"], "File layout")

        with ThreadPoolExecutor(3) as pool:
            jobs = {
                d.name: pool.submit(verify_layout, d)
                for d in ROOT.iterdir()
                if d.is_dir()
            }
            for name, job in jobs.items():
                with self.subTest(exercise=name):
                    job.result()

    def test_prerequisites(self):
        code = (ROOT / "bit_rotation/rol.c").read_text()
        for label, body in [
            ("Compilation", code.replace("unsigned n", "int unused;\n    unsigned n")),
            (
                "Compilation",
                code.replace(
                    "unsigned n",
                    "int a[value];\n    a[0] = 0;\n    unsigned n = a[0];\n    n",
                ),
            ),
            ("Clang format", code.replace("n =", "n=")),
            ("Headers", "#include <string.h>\n" + code),
            (
                "External functions",
                "extern int puts(const char *);\n"
                + code.replace("    return", '    puts("x");\n    return'),
            ),
            (
                "Coding style",
                code.replace("    return", "    n++;\n" * 60 + "    return"),
            ),
            (
                "Coding style",
                code
                + "".join(f"void f{i}(void)\n{{\n    return;\n}}\n" for i in range(10)),
            ),
            ("Coding style", code.replace("return (", "return (int)(")),
        ]:
            with self.subTest(stage=label, source=body[:120]):
                self.assertEqual(
                    self.grade("bit_rotation", {"rol.c": body})[1][0]["label"], label
                )
        for slug, change, label in [
            ("bit_rotation", {"trash.o": "x"}, "File layout"),
            ("fifo", {"Makefile": "library:\n\tfalse\n"}, "Makefile"),
            (
                "my_atoi",
                {"my_atoi.h": "#ifndef MY_ATOI_H\n#define MY_ATOI_H\n#endif\n"},
                "Header interface",
            ),
        ]:
            with self.subTest(stage=label):
                files = sources(local(ROOT / slug))
                self.assertEqual(self.grade(slug, files | change)[1][0]["label"], label)

    def test_wrong_answers(self):
        # Each substitution must pass the build and style gates and then
        # fail at least one named behavior check, independently of sanitizers.
        mutations = {
            "binary_cipher": ("^=", "+="),
            "binary_search": ("return -1;", "return 0;"),
            "binary_tree_dynamic": ("return -1;", "return 0;"),
            "bit_rotation": ("roll % 8", "roll % 7"),
            "bst": ("t->value = x;", "t->value = !x;"),
            "dlist": ("return l->size;", "return l->size + 1;"),
            "dlist_advanced": ("return result;", "return result + 1;"),
            "fifo": ("return f->size;", "return f->size + 1;"),
            "hash_map": ('"%s: %s"', '"%s:%s"'),
            "heap": ("putchar(' ')", "putchar(',')"),
            "heap_sort": ("a[i] >= a[j]", "a[i] <= a[j]"),
            "levenshtein": ("return res;", "return res + 1;"),
            "my_atoi": ("return neg ?", "return !neg ?"),
            "my_itoa": ('"0123456789"', '"0123456788"'),
            "my_itoa_base": ("s[i++] = '-';", "s[i++] = '+';"),
            "my_memcmp": ("a[i] - b[i]", "b[i] - a[i]"),
            "my_strcasecmp": ("return c + 32;", "return c + 31;"),
            "my_strcmp": ("*s1 - *s2", "*s2 - *s1"),
            "my_strcpy": ("return start;", "return start + 1;"),
            "my_strlowcase": ("<= 'Z'", "< 'Z'"),
            "my_strstr": ("return -1;", "return 0;"),
            "my_strtok_r": ("return 1;", "return 0;"),
            "rotx": ("len = 10;", "len = 9;"),
            "simple_fnmatch": ("*p == '?'", "*p == '!'"),
            "stack": ("return s->data;", "return !s->data;"),
            "test_a_bit": ("& 1u;", "& 0u;"),
            "vector": ("putchar(',')", "putchar(' ')"),
        }

        def verify_mutation(slug, old, new):
            files = sources(local(ROOT / slug))
            for path, body in files.items():
                if path.endswith(".c") and old in body:
                    files[path] = body.replace(old, new, 1)
                    break
            else:
                self.fail(f"Outdated mutation for {slug}")
            score, rows = self.grade(slug, files)
            self.assertLess(score, 100, rows)
            self.assertGreater(len(rows), 1, rows)
            self.assertTrue(
                any(
                    r["verdict"] in {"Wrong exit code", "Different stdout"}
                    for r in rows
                ),
                rows,
            )

        with ThreadPoolExecutor(3) as pool:
            jobs = {
                n: pool.submit(verify_mutation, n, *args)
                for n, args in mutations.items()
            }
            for name, job in jobs.items():
                with self.subTest(exercise=name):
                    job.result()

    def test_leak(self):
        code = (ROOT / "stack/stack.c").read_text().replace("    free(s);\n", "")
        score, rows = self.grade("stack", {"stack.c": code})
        self.assertLess(score, 100)
        self.assertIn("Memory error or leak", [r["verdict"] for r in rows])
