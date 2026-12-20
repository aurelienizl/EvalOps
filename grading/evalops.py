"""Public teacher API, loaded inside the private suite directory only."""

import json
import random
import sys
from pathlib import Path
from types import SimpleNamespace

_channel = sys.stdout
sys.stdout = sys.stderr
_snapshot = json.loads(Path("/suite/input.json").read_text())
config = _snapshot["config"]
files = _snapshot["files"]
rng = random.Random(config.get("seed"))
settings = config.get("settings", {})


def _request(op, **payload):
    print(json.dumps(dict(op=op, **payload)), file=_channel, flush=True)
    return json.loads(sys.stdin.readline())


def gate(name, passed, reason="Check failed"):
    """Fail the submission immediately if a prerequisite is missing."""
    if not passed:
        _request("fail", name=name, reason=reason)
        raise SystemExit(0)


def architecture(required=None):
    required = config["files"] if required is None else required
    gate("File layout", set(files) == set(required), "Missing or unexpected files")


def style():
    _request("style")


def gcc():
    _request("gcc")


def build(command=None):
    _request("build", command=command or config["build"])


def run(command=None, *, args=(), stdin="", seconds=None):
    """Run a program in the student workspace and return its captured streams."""
    result = _request(
        "run",
        command=command or config["run"],
        args=args,
        stdin=stdin,
        seconds=seconds or config["seconds"],
    )
    return SimpleNamespace(**result)


def check(name, passed, weight=1):
    """Score a custom Python assertion."""
    _request("check", name=name, passed=bool(passed), weight=weight)


def test(
    name,
    *,
    stdout="",
    stderr="",
    exit=0,
    args=(),
    stdin="",
    seconds=None,
    weight=1,
    private=False,
    command=None,
):
    return _request(
        "test",
        name=name,
        command=command or config["run"],
        stdout=stdout,
        stderr=stderr,
        exit=exit,
        args=args,
        stdin=stdin,
        seconds=seconds or config["seconds"],
        weight=weight,
        private=private,
    )


def cases(generators=None):
    """Run optional cases.yml. A generator yields input and expected lines."""
    for template in config["cases"]:
        case = template.copy()
        if "generate" in case:
            generate = getattr(generators, case.pop("generate"))
            lines, answers = zip(*generate(), strict=True)
            case.update(
                stdin="".join(line + "\n" for line in lines),
                stdout="".join(
                    f"{answer}\n" for answer in answers if answer is not None
                ),
            )
        test(**case)
