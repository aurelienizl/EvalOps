# Deliver an EvalOps course

A course is a directory that can live in its own repository. The teacher
supplies the subject, Docker build contexts, Python tests and public files.
EvalOps supplies Git admission, execution limits, scoring and feedback.

## Quick start

The [functions course](../examples/functions) is a complete example. Its
exercise tests a C function with a replacement header and a teacher driver.
Create the archive from the EvalOps repository root.

```sh
tar -C examples -czf functions.tar.gz functions
```

On the server, review the teacher's archive, including its Dockerfiles and
Python scripts, before installation. Use a trusted archive containing a single
course directory. Extract as the deployment user.

```sh
tar -xzf functions.tar.gz -C courses
scripts/start
```

Use `scripts/start` for this restart. It validates the catalog, builds missing
course images, imports tasks and documents in one database transaction and
starts the services. A plain Docker restart skips the catalog step. On an
already running classroom, `scripts/publish` performs the catalog and image
steps alone. For a separate directory, export `COURSES_DIR` with its absolute
path before either command. Use the same setting on subsequent starts.

For an update, replace the previous course directory with a fresh extraction
to avoid leaving removed files behind. Keep slugs and workdirs stable. Django
admin retains deadlines and publication choices. New tasks are published on
import. Unpublish retired tasks explicitly to preserve their reports.

## Layout

```text
functions/
  course.yml
  images/
    gcc/
      Dockerfile
  shared/
    standard.py
  length/
    README.md
    task.yml
    workspace/
      include/length.h
      main.c
    documents/
      length.h
    tests/
      main.py
      cases.yml
```

| Path | Purpose |
| --- | --- |
| `course.yml` | Course title, default language and shared options |
| `images/<name>/` | One Docker build context per image, including a Dockerfile and any build dependencies |
| `shared/` | Optional private Python helpers available to every exercise in this course |
| `<exercise>/README.md` | Student-facing Markdown subject |
| `<exercise>/task.yml` | Exercise metadata and settings |
| `workspace/` | Files copied over the temporary submission, preserving relative paths |
| `documents/` | Attachments for signed-in users on the published exercise page |
| `tests/main.py` | Required Python entry point for the private suite |
| `tests/` | Additional Python modules, private fixtures and optional YAML cases |

Empty workspace, documents and shared directories may be absent.
Placeholder files named `.gitkeep` are ignored. Use regular files without
symlinks. Each of workspace, shared and tests accepts up to 1 MiB. Documents
accept up to 20 MiB per exercise, including binary attachments. Each
directory tree accepts up to 200 files. Use simple ASCII filenames.

The **workspace is visible to student code** during evaluation. Never put
private tests or expected answers there. Teacher files override submitted
files of the same name. The student's Git repository and original submission
snapshot stay unchanged. To distribute a header and enforce its contents,
place a public copy in documents and a grading copy in workspace.

## Course and image configuration

A minimal `course.yml` can be as short as two fields. Add defaults for
settings reused across the course.

```yaml
title: Python fundamentals
language: Python
defaults:
  run: [python3, -B, main.py]
  seconds: 2
  memory: 128
```

Titles must be unique. Two courses may use the same language. Course folder
names accept letters, digits, underscores and hyphens. Reserve `images` and
`shared` for the course infrastructure. Other visible directories are exercises.

For a Python course, `images/python/Dockerfile` can contain one line.

```dockerfile
FROM python:3.13-slim
```

Add more contexts such as `images/numpy/Dockerfile` for exercises with other
dependencies. Each task picks an image by directory name. Use lowercase
letters, digits, underscores and hyphens, beginning with a letter.

The image needs Linux, `python3` (3.10+ recommended), `/bin/sleep`, `tar`
and GNU `/usr/bin/timeout`. The GCC helper also requires GCC, nm and any
enabled sanitizer runtime. Install dependencies at build time. Execution
uses a read-only root, no network, one CPU and a memory limit of 32–1024 MiB.
Use trusted, pinned base images for repeatability. EvalOps caches a tag based
on each build context's paths, modes and contents. Change the Dockerfile
when upgrading a base image. Preserve old images for historical reruns.

## Exercise metadata

For a minimal program, use a task such as the following in a folder named
`double`. The tag pattern would be `eval-double-*`.

```yaml
title: Double an integer
image: python
position: 1
difficulty: 1
submissions: 10
workdir: double
files: [main.py]
settings:
  upper_bound: 100
```

The first six fields are required. Difficulty ranges from 1 to 5. Position
orders exercises within a level. The exercise folder and workdir must each
be unique across the classroom because students share a single repository
across courses. Use lowercase letters, digits and internal hyphens beginning
with a letter, up to 50 characters. Override `language` if needed.

List every student path relative to the workdir under `files`, including
headers that the teacher will replace. A declared manifest is checked against
the original submission before staging. Missing or extra files score zero.
Omit `files` for custom layouts and inspect `lab.files` in Python. Admission
accepts up to 100 regular UTF-8 files and 1 MiB in total. Empty folders,
links, binaries and unsafe paths are rejected.

Exercise values override the course defaults. `settings` accepts arbitrary
JSON-compatible metadata for Python tests. `run`, `build` and `check` use
argument lists. The subject should describe the interface and constraints.
EvalOps renders the declared paths, flags, forbidden functions, coding rules,
time limit and public downloads automatically.

## Write tests in Python

The following `tests/main.py` uses both an exact comparison and a custom
assertion. It needs no separate tests YAML file.

```python
import evalops as lab

lab.architecture()
lab.test("Zero", stdin="0\n", stdout="0\n")
n = lab.rng.randint(1, lab.settings["upper_bound"])
result = lab.run(stdin=f"{n}\n")
lab.check(
    "Positive integer",
    not result.failure and result.code == 0
    and result.stdout == f"{2 * n}\n" and not result.stderr,
    weight=2,
)
```

The entry point runs inside the selected image, with the working directory
`/suite/tests`. Import sibling modules directly and read fixtures with relative
paths. Modules from `shared/` are also importable. Use distinct module names.
The built-in module name `evalops` is reserved. The student project is in
`/work`. Use the API to execute submitted code under a different user.
Never import student code into the teacher interpreter.

| Python API | Purpose |
| --- | --- |
| `lab.files` | Original student paths mapped to text before replacements |
| `lab.config`, `lab.settings` | Effective grading options and custom metadata |
| `lab.rng` | Random generator seeded once per submission for reruns |
| `lab.architecture(paths)` | Require an exact file list or use the declared manifest when called without arguments |
| `lab.style()` | Check original sources against built-in rules and run an optional custom checker on the merged project |
| `lab.gcc()` | Compile C units, check forbidden symbols and link one executable |
| `lab.build(command)` | Run an arbitrary build step or use the configured build command |
| `lab.gate(name, passed, reason)` | Stop with zero when a prerequisite fails |
| `lab.test(name, ...)` | Run and compare both streams and exit status, returning a boolean |
| `lab.run(command, ...)` | Run a command and return stdout, stderr, code and failure for custom checks |
| `lab.check(name, passed, weight=1)` | Record a custom graded assertion |
| `lab.cases()` | Run the optional list in `tests/cases.yml` |

Both `test` and `run` accept `command`, `args`, `stdin` and `seconds`.
Commands default to `run` from the configuration. Execution uses a distinct
runtime user per call. Check `result.failure` as well as `result.code` for
custom assertions. Report at least one test or check. An uncaught teacher
exception is a grading failure and is retried by the worker.

## Shared C checks

See [C defaults](c/course.yml) and [the reusable helper](c/shared/standard.py).
With `compiler: gcc`, configure `flags` and `run: [./answer]`. Each merged
C source is compiled once with the flags and `-I.` before linking. Reserve
`answer` for the executable. For function assignments, inject a teacher
`workspace/main.c`. For complete programs let students supply their own main.

```yaml
files: [include/length.h, src/length.c]
forbidden: [strlen, strnlen]
rules:
  max_line_length: 100
  no_tabs: true
  no_trailing_whitespace: true
```

Rules apply to the original files and override individual course rules.
For an additional checker, inject `workspace/style.py` and set
`check: [python3, -I, style.py]`. It runs against the merged tree with a
10-second limit. A build step has 30 seconds.

The GCC helper checks undefined external symbols in student objects with
`nm -u` and exempts injected teacher units. The supplied profile disables
GCC builtins and enables AddressSanitizer with leak detection. Symbol checks
cannot detect every indirect call. A sanitizer report fails the affected
standard test. Failed build and style gates end the evaluation with zero.

## Optional declarative cases

```yaml
- name: Empty string
  args: [""]
  stdout: "0\n"
- name: Diagnostic stream
  args: ["abcd", "diagnostic"]
  stdout: ""
  stderr: "4\n"
  exit: 2
  seconds: 1
  weight: 2
  private: true
```

Quote stream text and arguments. Include exact line endings. Expected stdout
is required for a static YAML case. Stdin and stderr default to empty and
exit defaults to zero. Expected exit values range from 0 to 123. A private
case hides the difference. Other mismatches show the first differing line.
Weights are integers from 1 to 100. The score is the percentage of passed
weight rounded down.

For generated cases use `generate: function_name` instead of stdin and stdout.
Pass the private Python module to `lab.cases(generated)`. Its generator yields
pairs of input and expected lines without trailing newlines. Use None for a
line without output. See [Fibonacci](c/fibo/tests).

Allow up to 100 execution calls and 900 seconds of combined test limits.
Each test has 1–30 whole seconds and a 32 KiB limit per output stream.
The controller allows 250 messages including helper calls and completion.
Keep Python processing between calls under 20 seconds. The worker stores
the scripts, seed, workspace files, image reference and recipe for reruns.

## Validate before delivery

From the EvalOps root, validation requires Python and PyYAML. A reference
run also requires Docker and builds the selected image if missing.

```sh
python -m grading examples
python -m grading examples length /path/to/solution/length
scripts/publish --check
```

The first command validates structure and Python syntax. The second runs
the actual suite and exits successfully only at 100%. Keep solutions outside
the delivered course. The third validates the deployment catalog without
building images or updating the database.
