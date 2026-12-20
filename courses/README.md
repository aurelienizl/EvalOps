# Adding a programming exercise

Create one directory per assignment, for example:

```text
courses/Foundations/fibo/
  README.md
  task.yml
```

The top bar lists each language with a published exercise. Set `language: Python`
to use the shared Python 3.13 profile and `main.py` entry file. See
[Rotate a list](Foundations/rotate/task.yml) for an example. A new language
appears automatically after you add its profile to `languages.yml` and
publish its first exercise. Sections group exercises within each course.

The folder slug is the
tag identifier. The workdir field names the folder students create. Keep both
unique across sections and stable after publishing. Start with a lowercase ASCII letter and use up to 50
letters, digits and internal hyphens. A new repository contains only [workspace.md](workspace.md)
as its root README.md. The task README.md renders as Markdown on the left of the exercise page.
Use headings, tables, lists and fenced code blocks. Raw HTML is disabled. Keep this catalog private, including its generators and test data.

## Define cases

```yaml
title: Fibonacci numbers
language: C
position: 2
workdir: fibo
submissions: 10
cases:
  - name: Base case
    stdin: "0\n"
    stdout: "0\n"
  - name: Larger input
    stdin: "25\n"
    stdout: "75025\n"
    weight: 3
    private: true
  - name: Complete range
    generate: fibonacci
```

Set `submissions` to a positive integer. This is the total allowance per
student for this exercise. Changing it and importing the catalog updates
the limit without erasing submissions. A superuser can reset one student's
allowance from the exercise page. Restoring files never resets quota.

Use strings for stdin and stdout. Optional args is a list of string arguments
appended to the run command. One to twenty cases are allowed. A case passes
on a successful exit and exact stdout, including spaces and final newlines.
Weights are integers from 1 to 100 and default to 1. The percentage is rounded
down. A wrong answer shows the first differing line with the changed span
highlighted, limited to a short window. The display escapes \n, \r and \t
and marks spaces with ␠. Private cases omit the diff. No case returns
stdin or diagnostics in the student report. Programs see their own input.

Use generate instead of fixed input and output to vary tests per submission.
The named function in [generators.py](generators.py) produces input lines
and expected replies. A reply of None means no output. EvalOps saves the
generated cases with the attempt, so retries and reruns are reproducible.
Keep test labels descriptive without listing values. Output checks alone
cannot prove how a student implemented a data structure. Review submitted
code when implementation details matter.

## Share a language or project profile

Add the compiler and run commands once in [languages.yml](languages.yml).
For instance, to support Node.js add the following profile and reference
JavaScript from task.yml.

```yaml
JavaScript:
  entry: main.js
  image: node:24-bookworm-slim
  run: [node, main.js]
  seconds: 5
  memory: 256
```

Use argument lists for run and optional build. A multi-file C project can use
`build: [make, answer]` and `run: [./answer]` with the GCC toolchain.
Build and run share a fresh sandbox per case. Images must supply sh, tar,
and /usr/bin/timeout with the KILL signal option. Preinstall dependencies,
as grading has no network. Use immutable image digests where reproducibility
matters. A saved recipe that uses a mutable tag can pick up a newer image.

Limits include 1–30 seconds per case including compilation, 32–1024 MiB RAM,
32 KiB per output stream, 100 regular UTF-8 files and 1 MiB of source per
exercise. Use simple ASCII filenames. File permissions are normalized, so
run scripts through their interpreter. GUI, interactive and networked tasks
require additional grading strategies.

## Validate and publish

For a running installation and an existing language, use the two commands
below from the project root. Validation checks the definitions. Publishing
updates the database in one transaction. Neither command changes a student's
Git repository. Select the course in the top bar to see the new exercise.

```sh
scripts/publish --check
scripts/publish
```

You can also mount a trusted solution directory to check the assignment
in the real grading sandbox before publishing.

```sh
scripts/ctl run --rm --no-deps -v "$PWD/courses:/app/courses:ro" -v "$PWD/../solutions/fibo:/answer:ro" worker python manage.py grade --check fibo /answer
```

Run `scripts/start` instead of `scripts/publish` when adding a new toolchain
image or changing Python generators. Keep the source files in the catalog
for subsequent builds. Startup imports the catalog without modifying existing repositories.
New assignments are initially published. Existing publication settings,
deadlines and historical submissions survive reimport. To retire a
task, unpublish it through Admin. Students create their own work directories.
