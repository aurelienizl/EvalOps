"""Small command bridge for shell suites."""

import sys

sys.path.insert(0, "/suite")
import evalops as lab  # noqa: E402

op, *args = sys.argv[1:]
if op == "files":
    for path in sorted(lab.files):
        print(path)
elif op == "layout":
    lab.architecture(args)
elif op == "build":
    lab.build(args)
elif op == "run":
    result = lab.run(args, stdin=sys.stdin.read())
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    sys.exit(125 if result.failure else result.code)
elif op == "check":
    name, status = args
    lab.check(name, int(status) == 0)
else:
    sys.exit(2)
