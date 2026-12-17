# Adding a programming exercise

Create one directory per assignment, for example:

```text
courses/Foundations/fibo/
  README.md
  task.yml
  starter/
    main.py
```

The section name groups exercises on the dashboard. The folder slug is the
Git directory and tag identifier. Keep it unique across sections and stable
after publishing. Start with a lowercase ASCII letter and use up to 50
letters, digits and internal hyphens. The student receives README.md and
the contents of starter/. The dashboard shows the instructions as plain text.
Keep reference solutions and tests out of starter/.

## Define cases

```yaml
title: Fibonacci numbers
language: Python
cases:
  - name: Base case
    stdin: "0\n"
    stdout: "0"
  - name: Larger input
    stdin: "25\n"
    stdout: "75025"
    weight: 3
    private: true
```

Use strings for stdin and stdout. Optional args is a list of string arguments
appended to the run command. One to twenty cases are allowed. A case passes
on a successful exit and matching stdout, ignoring trailing CR/LF characters.
Weights are integers from 1 to 100 and default to 1. The percentage is rounded
down. Public failures show expected and actual output and diagnostics. Private
cases show only their label, weight and verdict. Programs see their own input.
Expected answers stay in the worker.

## Share a language or project profile

Add the compiler and run commands once in [languages.yml](languages.yml).
For instance, to support Node.js add the following profile and reference
JavaScript from task.yml.

```yaml
JavaScript:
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

Startup imports the catalog and adds missing directories to enrolled
repositories. Students pull main to receive them. Existing solution folders
stay untouched. New tasks are initially published. Existing publication
settings, deadlines, quotas and historical submissions survive reimport.
To retire a task, unpublish it through Manage. After publishing an existing
task from Manage, run `scripts/ctl exec web python manage.py catalog` to
distribute missing folders from the current image.
