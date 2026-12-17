# EvalOps v2

A self-hosted programming classroom. Students edit locally, push to a private Git
repository, and request a grade with a tag. Teachers see the best score per
exercise, inspect submitted files, rerun saved tests, and export grades.

## Start a local classroom

Use Linux with Docker Engine, Compose v2 or newer, a local Docker socket at
`/var/run/docker.sock`, Git, OpenSSH and OpenSSL. Run from the repository root.

```sh
scripts/start
scripts/demo
cat .local-accounts
```

Open [EvalOps](http://127.0.0.1:8080/). The optional demo command creates
`teacher` and `alice` with random passwords on a new installation. The local
credentials file is private and ignored by Git. Change passwords through the
username in the navigation. For a real classroom skip the demo and use
[teacher setup](#teacher-setup).

The first start creates a private .env, builds the Django image, initializes
PostgreSQL and Forgejo, imports the catalog and pulls the toolchains. Allow
space for the GCC image. Two workers run by default. Change concurrency with
`WORKERS=3 scripts/start`. Use `docker compose stop` and `docker compose start`
to pause and resume. Named volumes hold all data. Removing volumes erases it.

## Student workflow

1. Sign in, open **Repository** and register an OpenSSH public key. If needed,
   generate a key with `ssh-keygen -t ed25519`. Paste only the .pub file.
2. Use the clone command on the page. Verify the SSH host fingerprint with
   your teacher. Work on main, one directory per exercise.
3. For example, implement Fibonacci in fibo/main.py and submit it.

```sh
git add fibo/main.py
git commit -m "Solve Fibonacci"
git push origin main
git tag eval-fibo-1
git push origin eval-fibo-1
```

4. Open the submission from **Overview** for case results. Use a new positive
   number for each attempt, including after a rejection. A regular push only
   saves work. Unknown exercise tags and unrelated tags are ignored.

**Recovery** is available on an exercise, a previous submission, or the whole
repository. Each change creates a commit on remote main, retaining previous
history and grades. A full reset replaces the entire tree with published
starter files. Save unpushed work first, then use `git pull --ff-only`.
If your checkout has diverged, clone into another directory and keep the old
copy until your local changes are safe.

## Teacher setup

```sh
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py enroll --student alice
docker compose exec -T web python manage.py enroll --csv /dev/stdin < /private/roster.csv
```

Use either enrollment command. The CSV header is `username,password` with one
initial password per user. Protect and remove the plaintext roster after use.
Names start with a lowercase ASCII letter, then letters, numbers or hyphens,
2–40 characters total. Repeating enrollment keeps existing passwords and work.
The **Manage** page controls publication, attempt limits and deadlines in UTC.
All enrolled students share the published catalog. Staff can inspect all work.
To revoke both Git access and login use
`docker compose exec web python manage.py suspend alice`. Disabling the Django
account alone leaves the Git key active.

[Authoring exercises and projects](courses/README.md) explains how to add
languages and reuse the grading engine.

## Architecture

- Django, server-rendered templates and HTMX provide the student and teacher UI.
  The web service provisions private repositories and repository-specific write
  deploy keys under a single Forgejo service account. Forgejo HTTP stays private.
  Forgejo Actions is disabled. Forgejo uses its own SQLite database in its volume.
- A signed create webhook identifies the repository by its Forgejo ID. EvalOps
  resolves the tag to a commit on main, reads only the selected directory with
  bare Git plumbing, and saves the source and grading specification. A tag name
  can produce only one submission per repository even if moved or recreated.
  The stored snapshot remains available after Git changes.
- PostgreSQL stores the Django data, immutable submission inputs and durable
  evaluation queue. Admission serializes quota checks per student. Workers
  claim rows with SELECT FOR UPDATE SKIP LOCKED. Increasing replicas increases
  concurrency without a broker. The web service has no Docker socket.
- The worker compares program output outside the sandbox. Each case uses a
  disposable container. Wrong answers, compile failures, timeouts and output
  limits count as attempts. Infrastructure failures retry up to three total
  executions and release quota on final failure. Workers reclaim abandoned jobs
  after 45 minutes. Teacher reruns use the saved files and tests without a new
  submission. The best completed percentage across all runs is retained.

## Operations

```sh
docker compose ps
docker compose logs -f web worker
docker compose exec -T web python manage.py reconcile
docker compose exec -T web python manage.py enroll --sync
```

Reconciliation scans existing tags after missed deliveries. It runs on startup
and can be scheduled with cron from the project directory. Deadlines are checked
at receipt or recovery time, never from student-controlled Git timestamps.
Only recognized tags still present can be recovered. Avoid publishing exercises
using names students have already tagged. Sync publishes missing directories
without overwriting work. Run it after publishing from the admin interface.

### Before public use

Keep the default loopback bindings for local testing. For a VPS, start from a
fresh .env generated by `scripts/init`. Set DOMAIN to your DNS hostname,
HTTPS=1, SSH_BIND=0.0.0.0 and SSH_PORT to a free port, e.g. 2222. Run
`COMPOSE_PROFILES=https scripts/start` to enable Caddy with automatic HTTPS.
Use that profile for later updates too. Expose only 80, 443 and the selected
Git SSH port to students. Keep administration access restricted. Verify TLS,
SSH fingerprints, login rate limiting at your edge, storage quotas, backups
and restore procedures before enrollment.

**Isolation boundary.** The provided single-host configuration is for local
evaluation and trusted classroom pilots. Worker access to Docker is effectively
host administration. Student containers have no Docker socket, host mounts,
network or credentials. They run as a non-root UID with a read-only root,
bounded tmpfs, no capabilities, limited processes, CPU, memory, output and
time. Containers share the host kernel. Use a dedicated grading VM or a
stronger sandbox for hostile code, with private authenticated DB connectivity.
Keep Forgejo and the worker patched. Restrict who can publish images and
profiles. Monitor Docker disk usage, repository growth, queue depth and worker
errors. Full Git history is fetched during snapshot creation. The exercise size
limit does not cap repository storage.

Back up the .env secrets, catalog, PostgreSQL database and Forgejo data together.
Quiesce writes and stop Forgejo before copying its volume, including its SQLite
database, repository data and SSH host keys. Test restoration on an isolated
host before relying on backups. Never commit secrets, learner files or exports.

## Verification

```sh
docker compose exec -T web python manage.py test
scripts/smoke
```

The smoke test creates a separate random Compose project using loopback ports
18080 and 12222, then removes only that project's volumes. It creates two
students, checks SSH isolation, submits Python and C through real Git tags,
waits for Docker grading, verifies recovery and checks reconciliation.

For a fast local test without Docker, install requirements.txt in a Python
3.13 environment and run `DJANGO_SECRET=test python manage.py test`. This
uses SQLite for isolated tests. Use PostgreSQL for running workers.

For an optional 30-student queue test on an idle development host, run the
command below. It uses a Django test database and two threads with separate
PostgreSQL connections. It runs 60 real Docker cases and checks the final
scores and claim counts. This measures the grading stage alone.

```sh
docker compose run --rm --no-deps -e RUN_GRADING_BURST=yes worker python manage.py test classroom.test_burst
```
