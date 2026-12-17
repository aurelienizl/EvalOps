# Adding a programming exercise

Create one directory per assignment, for example:

```text
courses/Foundations/fibo/
  README.md
  task.yml
```

The section name groups exercises on the dashboard. The folder slug is the
tag identifier. The unique workdir field names the folder students create. Keep it unique across sections and stable
after publishing. Start with a lowercase ASCII letter and use up to 50
letters, digits and internal hyphens. A new repository contains only [workspace.md](workspace.md)
as its root README.md. The task README.md appears on the exercise page as
plain text. Keep this catalog private, including its generators and test data.

## Define cases

```yaml
title: Fibonacci numbers
language: C
position: 2
workdir: fibo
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

Check definitions without publishing, then optionally mount a trusted solution
directory for a real grading run. Pull new toolchain images before doing so.

```sh
scripts/ctl run --rm --no-deps -v "$PWD/courses:/app/courses:ro" web python manage.py catalog --check
scripts/ctl run --rm --no-deps -v "$PWD/courses:/app/courses:ro" -v "$PWD/../solutions/fibo:/answer:ro" worker python manage.py grade --check fibo /answer
scripts/start
```

Startup imports the catalog without modifying existing repositories.
New assignments are initially published. Existing publication settings,
deadlines, quotas and historical submissions survive reimport. To retire a
task, unpublish it through Manage. Students create their own work directories.
