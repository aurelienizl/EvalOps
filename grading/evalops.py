"""Optional grading helpers. These run as part of the private teacher suite."""

import json
import os
import random
from pathlib import Path
from types import SimpleNamespace

from difference import diff

_channel = os.fdopen(3, "w", closefd=False)
_replies = os.fdopen(4, "r", closefd=False)
_snapshot = json.loads(Path("/suite/input.json").read_text())
config = _snapshot["config"]
files = _snapshot["files"]
injected = _snapshot["injected"]
rng = random.Random(config.get("seed"))
settings = config.get("settings", {})
_program = config.get("run")


def _request(op, **payload):
    print(json.dumps(dict(op=op, **payload)), file=_channel, flush=True)
    return json.loads(_replies.readline())


def feedback(*, errors=(), warnings=()):
    """Attach unscored diagnostic messages to this submission."""
    _request("feedback", errors=errors, warnings=warnings)


def gate(name, passed, reason="Check failed"):
    if not passed:
        _request("fail", name=name, reason=reason)
        raise SystemExit(0)


def architecture(required=None):
    if required is None:
        required = config["files"]
    gate("File layout", set(files) == set(required), "Missing or unexpected files")


def style(**rules):
    rules = rules or config.get("rules", {})
    for text in files.values():
        for line in text.splitlines():
            if rules.get("no_tabs"):
                gate("Coding rules", "\t" not in line, "Tabs")
            if rules.get("no_trailing_whitespace"):
                gate("Coding rules", line.rstrip() == line, "Trailing whitespace")
            if "max_line_length" in rules:
                gate(
                    "Coding rules", len(line) <= rules["max_line_length"], "Line length"
                )


def program(command):
    global _program
    _program = command


def build(command, *, stdin="", seconds=30, required=True):
    result = SimpleNamespace(
        **_request("build", command=command, stdin=stdin, seconds=seconds)
    )
    if required:
        gate(
            "Compilation",
            not result.failure and not result.code,
            result.failure or "Build failed",
        )
    return result


def gcc(flags=None, *, forbidden=None):
    options = dict(
        flags=config["flags"] if flags is None else flags,
        forbidden=config.get("forbidden", []) if forbidden is None else forbidden,
        units=sorted(p for p in set(files).union(injected) if p.endswith(".c")),
        injected=injected,
    )
    script = Path("/suite/c_build.py").read_text()
    result = build(
        ["python3", "-I", "-c", script], stdin=json.dumps(options), required=False
    )
    gate("Forbidden functions", result.code != 2, "Forbidden function referenced")
    gate(
        "Compilation",
        not result.failure and not result.code,
        result.failure or "Build failed",
    )


def run(command=None, *, args=(), stdin="", seconds=None):
    cmd = command if command is not None else _program
    if not cmd:
        raise ValueError("Provide a command or call program() first")
    result = _request(
        "run",
        command=[*cmd, *args],
        stdin=stdin,
        seconds=config["seconds"] if seconds is None else seconds,
    )
    return SimpleNamespace(**result)


def check(name, passed, weight=1, *, reason="Failed", difference=None):
    _request(
        "check",
        name=name,
        passed=bool(passed),
        weight=weight,
        verdict="Passed" if passed else reason,
        difference=difference,
    )
    return bool(passed)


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
    result = run(command, args=args, stdin=stdin, seconds=seconds)
    reason = result.failure
    difference = None
    if not reason:
        if any(
            marker in result.stderr
            for marker in (
                "ERROR: AddressSanitizer:",
                "ERROR: LeakSanitizer:",
                ": runtime error:",
                "AddressSanitizer:DEADLYSIGNAL",
            )
        ):
            reason = "Memory error or leak"
        elif result.code != exit:
            reason = "Wrong exit code"
        elif result.stdout != stdout:
            reason = "Different stdout"
            if not private:
                difference = diff(stdout, result.stdout)
        elif result.stderr != stderr:
            reason = "Different stderr"
            if not private:
                difference = diff(stderr, result.stderr)
    return check(name, not reason, weight, reason=reason, difference=difference)


def generated(name, factory, **options):
    lines, answers = zip(*factory(), strict=True)
    return test(
        name,
        stdin="".join(line + "\n" for line in lines),
        stdout="".join(f"{answer}\n" for answer in answers if answer is not None),
        **options,
    )


def cases(generators=None):
    """Replay cases stored by existing snapshots."""
    for template in config["cases"]:
        case = template.copy()
        if "generate" in case:
            generated(factory=getattr(generators, case.pop("generate")), **case)
        else:
            test(**case)
