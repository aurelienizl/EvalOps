# EvalOps C style checker

Use Docker and a POSIX shell from the directory containing `check-style`. The first run builds
the course image. The script mounts the source tree read-only and runs Clang
without network access. No Django installation or database is required.

```sh
./check-style /path/to/my_atoi my_atoi.c my_atoi.h
```

Supply paths relative to the exercise directory. Place any required starter
headers in the directory first. List only the files being graded. The
standalone command checks style and formatting. In EvalOps, run the full exercise to
check its layout, flags, allowed headers and symbols, linking and behavior.
A clean run or suggestions alone exit successfully. Blocking issues produce
a nonzero exit code. For example, a cast can produce this message.

```text
errors rol.c:4 [cast] Explicit C casts are forbidden.
```

The checker can travel with a course archive. To distribute only the checker,
keep `check-style`, `images/checked/Dockerfile` and the four files
`shared/style.py`, `shared/style.yml`, `shared/clang-tidy.yml` and
`shared/clang-format` in the same relative layout. The course image installs
GCC 14, LLVM 14, the matching Python bindings for libclang and PyYAML.

## Configure the policy

- [style.yml](shared/style.yml) sets the 60-line hard limit, a suggestion
  above 25 lines, 10 exported functions and one exported variable per
  source file, and four parameters. Static helpers still have length and
  parameter limits. The checker counts body lines containing non-comment
  tokens between the outer braces of formatted functions.
- [clang-tidy.yml](shared/clang-tidy.yml) selects native checks. Parameter
  limits come from the policy at runtime. Checks listed under `warnings`
  are advisory. Other enabled diagnostics block the build. Naming and macro
  parentheses are advisory by default. Keep the student instructions in
  sync when changing a limit.
- [style.py](shared/style.py) uses libclang to identify declarations,
  statements, casts, comments and tokens. It permits multiple variables in
  a for initializer. It rejects empty semicolon loop bodies, unsupported
  typedefs, explicit casts, goto, assembly and unparenthesized sizeof operands.
  Reserve NOLINT and clang-format off comments for teacher code.
- The [shared format](shared/clang-format) remains the formatting authority.
  Keep downloadable copies identical. This first version leaves complex
  macro expansion, complete header guard matching, switch exhaustiveness,
  prototype placement and the quality of documentation to review.

## Files to share

The standalone archive contains the checker and configuration. It excludes
exercise solutions, private grading drivers and credentials. Use the same
configuration files in the C course so local and graded results agree.
The command reads the source directory without changing student files.
The first image build requires an internet connection. Once built, you can
also run that image directly from the directory containing this guide.

```sh
docker build -t evalops-c-style images/checked
docker run --rm --network none --read-only --tmpfs /tmp:size=16m \
  -v "$PWD/shared:/style:ro" -v "/path/to/my_atoi:/work:ro" -w /work \
  evalops-c-style python3 -I /style/style.py my_atoi.c my_atoi.h
```

The checker's exit codes are 0 for success, 11 for formatting, 12 for
coding style and 13 for prohibited directives or headers. Other nonzero
statuses can indicate bad arguments, timeouts or tool failures.
