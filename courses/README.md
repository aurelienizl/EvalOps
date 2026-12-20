# Deliver an EvalOps course

A course is a directory that can live in its own repository. The teacher
supplies the subject, Docker build contexts, Python or shell suites and public files.
EvalOps supplies Git admission, execution limits, scoring and feedback.

## Quick start

The [functions course](../examples/functions) is a complete example. Its
exercise tests a C function with a replacement header and a teacher driver.
Create the archive from the EvalOps repository root.

```sh
tar -C examples -czf functions.tar.gz functions
```

On the server, review the teacher's archive, including its Dockerfiles and
scripts, before installation. Use a trusted archive containing a single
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
      check.sh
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
| `tests/main.py` or `tests/check.sh` | Private script selected by the task's entrypoint |
| `tests/` | Additional modules, private fixtures and helper scripts |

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

The image needs Linux, `/bin/sh`, `/bin/sleep`, `tar` and GNU `/usr/bin/timeout`.
Python suites and the optional shell helpers also require Python 3.10+.
The GCC helper requires GCC, nm and any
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
entrypoint: main.py
settings:
  upper_bound: 100
```

The first seven fields are required. Difficulty ranges from 1 to 5. Position
orders exercises within a level. The exercise folder and workdir must each
be unique across the classroom because students share a single repository
across courses. Use lowercase letters, digits and internal hyphens beginning
with a letter, up to 50 characters. Override `language` if needed.

The entrypoint is a path relative to the exercise's `tests/` directory.
Use a filename such as `main.py`, `check.sh` or `checks/grade.py`.
The launcher passes the path as a single argument through `/bin/sh`.
It runs Python scripts with isolated Python 3 and shell scripts with POSIX
`sh`. Scripts do not need executable permissions. Shell command strings,
absolute paths and parent directory references are invalid.

The script decides which files are required, whether to compile and how to
evaluate results. Document the required layout, compiler flags and rules in
the student-facing subject. Put arbitrary JSON-compatible exercise data in
`settings`. Exercise values override course defaults.

Git admission accepts up to 100 regular UTF-8 files and 1 MiB in total.
Empty folders, links, binaries and unsafe paths are rejected. The original
submission remains available to the teacher script even when a workspace
file replaces a student file.

## Python entrypoint

With `entrypoint: main.py` the following script grades the double exercise.

```python
import evalops as lab

lab.architecture(["main.py"])
lab.program(["python3", "-B", "main.py"])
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

The two occurrences of `main.py` in the script refer to the student's file
in `/work`. The teacher entrypoint runs privately in `/suite/tests`.
Import modules from that directory or the course's `shared/` directory.
Use distinct module names. EvalOps reserves `evalops` and `difference`.

Use the helpers to build and run submissions under separate user IDs.
Never import or execute student code directly in the teacher process.
Report at least one test or check. Uncaught Python exceptions are suite
errors and trigger a worker retry.

| Python API | Purpose |
| --- | --- |
| `lab.files` | Original student paths mapped to text before replacements |
| `lab.settings` | Custom metadata from the task or course |
| `lab.rng` | Seeded random generator for repeatable reruns |
| `lab.architecture(paths)` | Require an exact file list. Omit this call for flexible layouts or implement custom checks on `lab.files`. |
| `lab.style(no_tabs=True)` | Check original sources. Other options are `no_trailing_whitespace` and `max_line_length`. |
| `lab.gcc(flags, forbidden=())` | Compile C units, check forbidden external symbols and link one executable |
| `lab.build(command)` | Run an argument list as the build user. Failure ends the submission with zero unless `required=False`. |
| `lab.program(command)` | Set a default runtime argument list |
| `lab.gate(name, passed, reason)` | Stop with zero when a prerequisite fails |
| `lab.test(name, ...)` | Execute a command, compare its outputs and exit code, and report a result |
| `lab.run(command, ...)` | Return stdout, stderr, code and failure for custom checks |
| `lab.check(name, passed, weight=1)` | Record a custom graded assertion |
| `lab.generated(name, factory)` | Run an input generator yielding pairs of lines. Use None for a line without output. |

Both `test` and `run` accept `command`, `args`, `stdin` and `seconds`.
Use a list of strings for each command. A standard test expects empty
stdout, empty stderr and exit status zero unless specified. Pass exact text
including line endings. Use `private=True` to suppress the first differing
line. Standard tests fail on sanitizer errors. For custom checks inspect
both `result.failure` and `result.code`.

## Shared C checks

The [C helper](c/shared/standard.py) contains the course's compilation flags.
[Hello World](c/hello/tests/main.py) calls it and defines two tests. The
[functions example](../examples/functions/length/tests/main.py) sets its own
multi-file layout and coding rules.

```python
import evalops as lab
from standard import prepare

prepare(
    ["include/length.h", "src/length.c"],
    forbidden=["strlen", "strnlen"],
    rules=dict(max_line_length=100, no_tabs=True),
)
lab.test("Empty string", args=[""], stdout="0\n")
```

The GCC helper compiles each merged C source once with the supplied flags
and `-I.` before linking `answer`. To test a function, provide a driver in
`workspace/main.c`. For complete programs let students supply their own main.
The helper uses `nm -u` on student objects and exempts injected teacher units.
It checks ordinary external references and cannot detect every indirect call.
The supplied course disables GCC builtins and enables AddressSanitizer.
Teachers can replace this helper with their own build and check sequence.

## Shell entrypoint

Set `entrypoint: check.sh` and write `tests/check.sh`. A standalone script can
inspect files in `/work`. Exit 0 passes and exit 1 fails the submission.
Exit codes above 1 indicate a suite error. The optional helper functions
support separate checks, protected execution and partial scores.

```sh
#!/bin/sh
set -eu
. /suite/evalops.sh
lab layout main.c
lab build gcc -std=c99 -Wall -Wextra -Werror -pedantic main.c -o answer
if output=$(lab run ./answer) && [ "$output" = "Hello, World!" ]; then
    lab check "Greeting" 0
else
    lab check "Greeting" 1
fi
```

`lab files` lists the original student paths. `lab layout` accepts required
paths as separate arguments. `lab build` stops grading on failure. `lab run`
forwards stdin, stdout, stderr and the exit code. Execution limits return
status 125. `lab check` records a label and a shell status, with zero meaning
pass. After recording checks, exit zero to retain their weighted score.
Exit one overrides the report with a failed suite. File descriptors 3 and
4 are reserved for the grading protocol.

Shell command substitution removes trailing newlines. For byte-exact
comparison, see the [alternate shell suite](../examples/functions/length/tests/check.sh).
The example archive includes both scripts. Changing only the entrypoint
switches between them.

## Limits

The worker enforces up to 120 build and execution calls with a combined
limit of 1,200 seconds. Each call accepts 1–30 whole seconds and up to
32 KiB per output stream. Build commands default to 30 seconds. The
controller allows 250 messages including helper calls and completion.
Keep processing between calls under 20 seconds. Weights are integers from
1 to 100. The score is the percentage of passed weight rounded down.
The worker stores the selected entrypoint, scripts, seed, workspace files,
image reference and recipe for reruns.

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
