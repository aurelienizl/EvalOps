# Authoring guide

The catalog is private teacher content. Use a single folder for each exercise or
multi-file project. Keep its slug unique across the catalog. For example:

```text
courses/
  profiles.yaml
  Foundations/
    fibo/
      exercise.yaml
      subject.md
      starter/
        main.py
```

The folder under courses is the section label. The exercise folder becomes the
repository path and tag identifier. Use lowercase letters, digits and internal
hyphens, beginning with a letter. Keep slugs stable as they identify grades.

Write the instructions in subject.md. The dashboard displays plain text, and
the student receives a README.md and the contents of starter/. Place private
tests outside starter/. Write exercise.yaml like this:

```yaml
title: Fibonacci sequence
profile: python
tests:
  - name: Zero
    input: "0\n"
    output: "0"
  - name: Larger index
    input: "21\n"
    output: "10946"
    points: 3
    hidden: true
```

Use quoted strings for input and output. Each test has a positive weight
(default 1). The integer score is 100 times the fraction of points earned,
rounded down. Output comparison ignores final CR/LF characters. Public cases
show expected output, actual output and diagnostics when a test fails. Hidden
cases show only names, weights and status. A program necessarily sees the input
of its own test. Reference answers remain outside the container.

## Reuse one toolchain across many assignments

Add a profile once to profiles.yaml. For example, for JavaScript:

```yaml
javascript:
  image: node:24-bookworm-slim
  run: [node, main.js]
  memory: 256
  timeout: 5
```

A profile supplies an optional build command, required run command, Docker image,
memory in MiB and timeout in seconds. Commands are argument lists. Use a separate
profile for projects with a different build system. A multi-file C project
could use `build: [make, solution]` and `run: [./solution]`. The image must
already contain all dependencies, sh, tar and /usr/bin/timeout supporting
`-s KILL`. Build and run share a fresh sandbox for each case. The combined
timeout includes compilation. Test your image with the configured limits and
pin image digests for reproducibility. Image tags alone can change over time.

The supplied engine handles stdin/stdout programs. For GUI, database, network
or interactive exercises a different test strategy will be needed. Submissions
are limited to 100 regular UTF-8 files, 1 MiB total, with simple filenames and
no symlinks. Profiles support 1–20 cases, 1–30 seconds per case, 32–1024 MiB,
and 32 KiB per output stream. Build artifacts live only in that case's sandbox.

## Validate and publish

```sh
docker compose run --rm --no-deps -v "$PWD/courses:/app/courses:ro" web python manage.py catalog --check
scripts/start
```

Start imports content, pulls missing images, and adds missing directories to
all repositories. Existing exercise folders are left untouched. Returning
students pull main. Existing deadlines, quotas and publication settings survive
reimport. New exercises are initially published. Unpublish retired items in
Manage, as removing a YAML file alone preserves the database record and history.

To run a trusted reference solution locally with the exact same grading code,
mount its folder read-only into a temporary worker. This example assumes a
working checkout at ../solutions/fibo and a running installation.

```sh
docker compose run --rm --no-deps -v "$PWD/../solutions/fibo:/solution:ro" worker python manage.py checksolution fibo /solution
```

The command exits with an error on any failed case. Keep solution directories
outside your starter tree and never include passwords or private keys.
