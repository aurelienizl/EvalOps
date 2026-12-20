# Author a course

One classroom shares a catalog. Each course has a title and a default language.
Different courses can use the same language. An exercise can override it.

Start with [Hello World](c/hello) for a program, [Rotate a list](python/rotate)
for Python, or [String length](../examples/length) for a C function with a
teacher driver and replacement header. Copy the last example into `c/length/`
to include it in this catalog.

## Directory layout

Keep the catalog private. Only the subject, public requirements and grading
feedback are intended for students. The catalog can live in its own repository.

```text
courses/
  languages.yml
  c/
    course.yml
    length/
      README.md
      task.yml
      tests.yml
      overlay/                 optional teacher files
        include/length.h
        main.c
```

The course directory name is organizational. In `course.yml`, use a unique
title for the navigation bar and a language from [languages.yml](languages.yml).

```yaml
title: Introduction to programming
language: C
```

The exercise directory name forms the submission tag, here `eval-length-*`.
The student submits files inside the `workdir` directory on main. Exercise
identifiers and workdirs must each be unique across the classroom. Use
lowercase letters, digits and internal hyphens, beginning with a letter, up to
50 characters. Keep identifiers stable once students have submitted.

Write the subject in Markdown in `README.md`. Describe the interface,
constraints, expected streams, return values and any special test limits.
Do not include solutions or private cases. EvalOps adds the required paths,
compiler flags, prohibited functions and built-in coding rules automatically.

## Exercise metadata

```yaml
title: String length
position: 5
workdir: length
submissions: 10
difficulty: 2
files: [include/length.h, src/length.c]
forbidden: [strlen, strnlen]
rules:
  max_line_length: 100
  no_tabs: true
  no_trailing_whitespace: true
```

The first six fields are required. Difficulty ranges from 1 to 5. Position
orders exercises within a level. Use `language: Python` to override the
course default. Rules apply to original student files. Each line is measured
in Unicode characters excluding the line ending. Settings in the exercise
override the profile's corresponding rule. A task's forbidden list replaces
the profile list.

List **every student file** relative to the workdir, including any required
header that the grader will replace. In the example the submission must contain
exactly `length/include/length.h` and `length/src/length.c`. Only paths inside
the workdir count. Git does not track empty directories. Use regular UTF-8
text files, at most 100 files and 1 MiB total per submission. Empty or missing
folders, unsafe paths, links, binaries and oversized submissions are rejected
at admission. A valid text submission with a missing or unexpected path gets
zero and consumes an attempt.

## Teacher files and builds

Place files to add or replace under `overlay/` using their final paths
relative to the project root. The grader checks the submitted tree first,
then stages the merged tree once, with teacher files taking precedence. The
original Git repository and submitted snapshot stay unchanged. Overlay files
are part of the project and may be read by student code. Keep expected answers
and private data in `tests.yml`, outside the overlay.

The C profile compiles each `.c` file once with the flags in `languages.yml`
and `-I.`, then links one `answer` executable. Reserve that output name.
For a function assignment, supply `overlay/main.c` as the test driver.
It can select the function call via command-line arguments or stdin. Each
case starts the executable afresh. For an executable assignment the student
can supply their own main function.

The C checker examines undefined symbols in student object files using
`nm -u` with GCC builtins disabled. It exempts teacher translation units.
This detects ordinary external references and does not prove that every
possible indirect call or alternative implementation is absent. AddressSanitizer
runs with leak detection enabled. A reported sanitizer error fails that case.
Compilation, layout, forbidden function and coding rule failures stop the
submission with zero.

For an additional style checker, supply a script such as `overlay/style.py`
and set `check: [python3, -I, style.py]` in the task or profile.
It runs inside the container against the merged tree before compilation.
It must finish in 10 seconds and return zero. The build budget is 30 seconds.

## Tests

Write an ordered YAML list in `tests.yml`. Quote text, especially numbers,
empty strings and words such as YES. Double quotes interpret newline escapes.

```yaml
- name: Empty string
  args: [""]
  stdout: "0\n"
- name: Spaces
  args: ["a b c"]
  stdout: "5\n"
  seconds: 1
  weight: 2
- name: Diagnostic stream
  args: ["abcd", "diagnostic"]
  stdout: ""
  stderr: "4\n"
  exit: 2
  private: true
```

| Field | Meaning |
| --- | --- |
| `name` | Required public label. Give a hint without exposing data. |
| `stdin` | Exact text sent to the process. Defaults to empty. |
| `args` | List of strings appended to the run command. Defaults to empty. |
| `stdout` | Required expected text, including the final newline if any. |
| `stderr` | Expected error output. Defaults to empty. |
| `exit` | Expected exit status from 0 to 123. Defaults to zero. Higher codes are reserved for execution failures and signals. |
| `seconds` | Wall-clock limit per case, 1–30 whole seconds. Defaults to the profile value. |
| `weight` | Integer from 1 to 100. Defaults to 1. |
| `private` | Suppress the first differing line. Defaults to false. |

Use 1–100 cases, up to 900 seconds of combined test limits. Each stream has
a 32 KiB output limit. Tests run in order even after a failed case. Each
gets a separate process and user in the same disposable submission container.
Do not depend on shared state. The working tree belongs to the build user,
so runtime files should use temporary storage. The score is the percentage
of passed weight rounded down. Results omit raw diagnostics and input.

The bundled catalog also uses optional [built-in generators](../grading/generators.py).
For example `- {name: Mixed operations, generate: stack}` generates stdin and
stdout instead of defining them directly. Ordinary tests need no Python code.
A submission stores its materialized inputs, expected results, overlay,
commands and sources for reruns. Pin images by digest for reproducibility.

## Other language profiles

Add a key to `languages.yml`. Use argument lists for `run` and optional
`build`. The built-in GCC compiler mode replaces the generic build step.

```yaml
Python:
  image: python:3.13-slim
  run: [python, -B, main.py]
  seconds: 2
  memory: 128
```

Use a trusted Linux image with `/bin/sleep`, `tar` and GNU `/usr/bin/timeout`.
GCC mode also requires Python 3, gcc, nm and sanitizer runtimes. Dependencies
must already be present. The container has no network and runs with one CPU,
32–1024 MiB memory, a read-only root and limited temporary storage.
An exercise can override `run` or a generic `build` for another entry point.

## Validate and publish

From the EvalOps root, use Python 3.13 and PyYAML. Validation needs neither
Django nor Docker. To evaluate a solution, install Docker and pull the
configured image first. Pass the directory containing the submitted files,
not the parent repository. Keep solutions outside the catalog.

```sh
python -m grading courses
python -m grading courses hello /path/to/solution/hello
```

The second command prints case verdicts and exits successfully only at 100%.
To publish your own trusted catalog, set an absolute directory on the host.

```sh
export COURSES_DIR=/path/to/private/catalog
scripts/publish --check
scripts/publish
```

The default is the bundled `courses/` folder. Use `scripts/start` for first
deployment and when adding images. Keep the same environment setting on
future starts. Publishing updates tasks atomically and leaves student
repositories alone. New exercises are initially published. Publication
and deadlines for existing exercises remain under Django admin control.
Unpublish retired exercises explicitly. Removing their files alone leaves
their records in the database.
