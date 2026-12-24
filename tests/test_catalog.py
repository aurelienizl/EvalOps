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

    def test_christmas(self):
        names = ["christmas_tree", "candy_cane", "snowflake", "crystal_snowflake"]
        tasks = [t for t in self.tasks.values() if t["course"] == "Christmas"]
        self.assertEqual(
            [t["workdir"] for t in sorted(tasks, key=lambda t: t["position"])],
            names,
        )
        standard = self.tasks["bit_rotation"]["recipe"]
        for name in names:
            with self.subTest(exercise=name):
                recipe = self.tasks[name]["recipe"]
                self.assertEqual(recipe["image"], standard["image"])
                for path, data in standard["suite"].items():
                    if path.startswith("shared/"):
                        self.assertEqual(recipe["suite"][path], data)
                files = sources(local(Path("tests/christmas") / name))
                score, rows = self.grade(name, files)
                self.assertEqual(score, 100, rows)
                self.assertEqual(len(rows), 9 if "snowflake" in name else 1)
                # One extra space on stdout must invalidate every picture.
                path = name + ".c"
                files[path] = files[path].replace(
                    "    return 0;", '    printf(" ");\n    return 0;'
                )
                score, rows = self.grade(name, files)
                self.assertEqual(score, 0)
                self.assertEqual({r["verdict"] for r in rows}, {"Different stdout"})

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

    def test_style_false_positives(self):
        rol = (ROOT / "bit_rotation/rol.c").read_text()
        helpers = "".join(
            f"static int f{i}(void)\n{{\n    return {i};\n}}\n" for i in range(10)
        )
        calls = "".join(f"    f{i}();\n" for i in range(10))
        code = helpers + rol.replace("    return", calls + "    return")
        for extra in (
            'const char *label = "goto asm // /* NOLINT";\n' + rol,
            "typedef int (*callback)(int);\n" + rol,
            "#include <stddef.h>\nvoid *g_pointer = NULL;\n" + rol,
            rol.replace(
                "    return",
                "    for (int i = 0, j = 0; i < j; i++, j++)\n        continue;\n    return",
            ),
            code,
            rol.replace(
                "    return", "    /* A line of documentation */\n" * 65 + "    return"
            ),
        ):
            with self.subTest(source=extra[:90]):
                score, rows = self.grade("bit_rotation", {"rol.c": extra})
                self.assertEqual(score, 100, rows)

    def test_actionable_style_errors(self):
        rol = (ROOT / "bit_rotation/rol.c").read_text()
        for rule, source in (
            ("cast", rol.replace("return (", "return (int)(")),
            ("control", rol.replace("    return", "    goto done;\ndone:\n    return")),
            ("typedef", "typedef int number;\n" + rol),
            ("sizeof", rol.replace("roll % 8", "roll % sizeof value")),
            ("extension", "int g_value __attribute__((unused));\n" + rol),
            ("exports", "int a;\nint b;\n" + rol),
            (
                "empty-loop",
                rol.replace(
                    "    return", "    while (value > 0)\n        ;\n    return"
                ),
            ),
            (
                "readability-isolate-declaration",
                rol.replace("unsigned n = roll % 8;", "unsigned m = 8, n = roll % m;"),
            ),
            (
                "readability-function-size",
                "int five(int a, int b, int c, int d, int e)\n{\n    return a + b + c + d + e;\n}\n"
                + rol,
            ),
            ("suppression", "// NOLINTNEXTLINE\n" + rol),
            (
                "body-length",
                rol.replace("    return", "    n++;\n" * 59 + "    return"),
            ),
        ):
            with self.subTest(rule=rule):
                score, rows = self.grade("bit_rotation", {"rol.c": source})
                self.assertEqual(score, 0, rows)
                errors = rows[0].get("errors", [])
                self.assertTrue(
                    any(f"[{rule}]" in m and m.startswith("rol.c:") for m in errors),
                    rows,
                )

    def test_suggestions_do_not_change_score(self):
        rol = (ROOT / "bit_rotation/rol.c").read_text()
        # 60 code lines including the declaration and return, plus comments.
        source = rol.replace(
            "    return",
            "    /* Do not count this. */\n" + "    n += 0;\n" * 58 + "    return",
        )
        source = source.replace("value", "inputValue")
        score, rows = self.grade("bit_rotation", {"rol.c": source})
        self.assertEqual(score, 100, rows)
        self.assertEqual(len(rows), 4)
        warnings = "\n".join(rows[0]["warnings"])
        self.assertIn("[body-length-advice]", warnings)
        self.assertIn("[readability-identifier-naming]", warnings)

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
