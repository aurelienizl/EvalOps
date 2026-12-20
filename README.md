# EvalOps · Native Git edition

Each student works in one private repository. A push to main saves work.
A new tag such as `eval-binary_search-1` submits just the `binary_search/` directory. The SSH
terminal reports admission, and the dashboard shows grades and feedback.

## Local setup

Use Linux with Git, OpenSSH, OpenSSL, Docker Engine with a local
`/var/run/docker.sock` and Docker Compose. Run commands from the project root.

```sh
scripts/start
scripts/demo
cat .native/accounts
```

Open [the classroom](http://127.0.0.1:8080/). The optional demo command is
for a fresh local installation. It provisions the teacher and alice accounts
with random passwords. Sign in with each to see both experiences.

- `scripts/ctl` wraps Docker Compose and creates a private `.native/config`
  on first use. Configuration, credentials, repositories and database volumes
  are separate from earlier versions. A new installation starts empty.
- `scripts/start` builds the services, runs migrations, builds referenced course images,
  imports assignments, starts two workers and checks
  for missed submissions. It prints the SSH host key fingerprint.
- Use `scripts/ctl ps`, `scripts/ctl logs -f web git worker` and
  `scripts/ctl stop` / `scripts/ctl start` for routine operation.
  Use `WORKERS=3 scripts/start` to change concurrency. Removing volumes erases data.

## Student workflow

1. Generate an SSH key with `ssh-keygen -t ed25519` if needed. Open
   **Profile** and paste the contents of the .pub file. Keep the private
   key local. Each key can belong to only one student.
2. Copy the Git URI from your profile. Verify the host fingerprint with
   your teacher, especially if a previous installation used the same port.
3. Choose a course in the top bar. All courses share one repository.
   A fresh checkout contains only README.md. Each exercise lists its folder,
   required files, compiler settings when applicable and tag pattern.
   For example, Bit Rotation expects `eval-bit_rotation-*` on a commit from main.
4. Follow the report path in the terminal or open **Recent submissions**.
   Use a new positive number for each attempt. The server counts attempts
   independently. An accepted Git tag stays permanent even if grading admission
   fails because of a deadline, exhausted quota or invalid files.

To undo a mistake, remove one folder with **Reset exercise** or use **Restore
submission** on an earlier report. **Profile** also provides a full reset,
which replaces the entire main tree with only README.md.
Each change produces a new commit. Previous grades and commits remain available.
Save local work before synchronizing. If local history
has diverged, clone into a second directory and recover any unpushed changes.

## Teaching

For an actual class, skip the demo and use a staff account and student logins.

```sh
scripts/ctl exec web python manage.py createsuperuser
scripts/add-student
scripts/ctl exec -T web python manage.py enroll --csv /dev/stdin < /private/roster.csv
```

Run `scripts/add-student` from the server terminal. Enter each username
and confirm the hidden initial password. An empty username ends the session.
Existing accounts are skipped. For bulk enrollment use a CSV with a `username,password` header.
Names contain 2–40 lowercase ASCII letters, numbers or hyphens, beginning
with a letter. Keep rosters private and remove plaintext passwords after
distribution. Existing passwords survive repeated imports. Students change
their password by selecting their username in the navigation.

The dashboard shows the best completed percentage by student and exercise,
with CSV export. Choosing a course in the top bar filters scores, recent submissions and the export. Select a score to review a student's submissions and code.
Reruns use the original snapshot and recipe and consume no new attempt.
**Admin** controls publication and deadlines (UTC). Set each exercise's
`submissions` limit in task.yml. On the dashboard select a student's score,
then **Reset quota** to restore their full allowance for that exercise.
Only a Django superuser can do this. Earlier tags, reports and grades remain.
Continue with the next unused tag number. All students see
the same published catalog. To suspend a student, deactivate their user in
`/admin/auth/user/`. The Git gateway checks active status on authentication
and each Git command. Already running transfers can finish.

## Install a course

For a reviewed teacher archive containing one course directory, run the
following from the repository root. The full startup command discovers
courses and builds their images. A plain container restart skips this step.

```sh
tar -xzf functions.tar.gz -C courses
scripts/start
```

[Authoring exercises and multi-file projects](courses/README.md) explains
how to select a Python or shell entrypoint, publish a course, test reference solutions
and inject a driver for non-executable assignments. The standalone
[grading package](grading/) needs Python and PyYAML for validation and
Docker for execution. It has no dependency on Django, Git or PostgreSQL.

## Design

| Component | Responsibility |
| --- | --- |
| Django web | Authentication, key registration, dashboards, bare Git restoration and teacher tools |
| OpenSSH gateway | Key lookup, repository isolation, branch rules and submission hooks |
| PostgreSQL | Users, catalog, snapshots, grading queue, reports |
| Worker replicas | Claim jobs, run disposable containers, compare outputs outside the sandbox |
| Caddy, optional | HTTPS termination |

The web service and Git gateway use the same local bare repositories. The
gateway runs [a restricted key command](ssh/access) which matches only clone,
fetch and push on the authenticated student's path. The path on disk comes
from a numeric database ID. The [pre-receive hook](ssh/hooks/pre-receive)
enforces fast-forward main, new tags only, published exercises and commit
ancestry. The [post-receive hook](ssh/hooks/post-receive) records the exact
commit, source and recipe. No webhooks or separate Git platform are involved.

Admission locks one student's workspace while checking quotas. Database
uniqueness prevents double admission. Git and PostgreSQL have separate
transactions. After any interruption, run the following command. It also runs
at application startup. Schedule it periodically for unattended operation.

```sh
scripts/ctl exec -T web python manage.py reconcile
```

Recovery reads server-generated tag reflogs to enforce deadlines when the
receipt is available. If absent, the recovery time applies. Keep reflogs in
backups. If changing exercises or deadlines after an outage, reconcile first.

The [worker](lab/jobs.py) claims waiting jobs with PostgreSQL row locks and
SKIP LOCKED. It retries infrastructure failures up to three total executions,
reclaims abandoned work after 40 minutes and ignores stale worker results.
A final infrastructure failure releases quota. Student code failures count as
attempts. Parallelism is one active submission per worker replica.

## Deployment boundaries

The default configuration listens on loopback only. For a VPS, use
`scripts/ctl config --quiet` to initialize configuration. In `.native/config`
set DOMAIN to the DNS name, SSH_BIND to the student-facing address,
GIT_PORT to an available port, HTTPS=1 and COMPOSE_PROFILES=https. Run
`scripts/start`. Verify HTTPS and the SSH fingerprint. Expose only the Git
port and ports 80/443 to students. Restrict administrative SSH separately.
Keep PostgreSQL and the internal web listener private.

**Treat the supplied single-host deployment as a classroom pilot.** Worker
access to the Docker socket is equivalent to host administration. Each submission
runs in one disposable container as non-root users without a network, credentials, capabilities or host
mounts, with a read-only root filesystem, bounded temporary storage, a time
limit and CPU, memory, process and output limits. Each case has a distinct runtime UID and shares the submission container,
including its temporary space and process namespace. The private Python or shell entrypoint runs
as a separate user with a private directory. Only teacher-provided workspace files
are merged with student files. Containers share the host
kernel. Use an isolated grading host or stronger sandbox before accepting
hostile code. Give remote workers authenticated private database access.
Keep toolchain images and teaching profiles under trusted control.

Plan login throttling, host and repository storage quotas, monitoring and
off-site backups before public launch. The 12 MiB push limit and 1 MiB
exercise limit do not bound total repository growth. Monitor disk use and
inspect any orphaned containers labeled `evalops.case=1` after abrupt
worker termination. For consistent backups, pause submissions and writes,
stop services, then back up the database, repositories, SSH host keys,
configuration, courses and Caddy certificates. Test restores independently.

## Tests

```sh
python -m unittest discover -s tests
scripts/ctl exec -T web python manage.py test lab.tests.Classroom
scripts/smoke
scripts/ctl run --rm --no-deps -T -e LAB_BURST=yes worker python manage.py test lab.tests.Burst
```

The smoke test creates a separate random Compose project on loopback ports
18089 and 13222. It installs the sample course from a tarball and uses real keys, two students, Git pushes, PostgreSQL and
Docker, then removes only its own volumes. The optional burst test runs 30
four-case C submissions through two worker threads in a test database. It
measures the grading stage alone. Run these on an idle development host.

For fast local development, install requirements.txt in a Python 3.13
environment with Git and OpenSSH available and run
`python manage.py test lab.tests.Classroom`. SQLite is used only when no
database host is configured. Run deployed workers on PostgreSQL.
