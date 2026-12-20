"""The grading policy has no Django, Git or database dependency."""

import json
from pathlib import Path

from .content import arguments, local, materialize, number, require, sources
from .controller import drive
from .difference import diff
from .sandbox import execute, sandbox


def failure(label, verdict):
    return 0, [dict(label=label, passed=False, verdict=verdict)]


def style(files, rules):
    for text in files.values():
        for line in text.splitlines():
            if rules.get("no_tabs") and "\t" in line:
                return "Tabs"
            if rules.get("no_trailing_whitespace") and line.rstrip() != line:
                return "Trailing whitespace"
            if "max_line_length" in rules and len(line) > rules["max_line_length"]:
                return "Line length"
    return None


def prepare(name, recipe, files):
    if "check" in recipe and "suite" not in recipe:
        result = execute(name, recipe["check"], 10, user=10001)
        if result.failure or result.code:
            return failure("Coding rules", result.failure or "Check failed")
    if "compiler" in recipe:
        overlay = recipe.get("workspace", recipe.get("overlay", {}))
        units = sorted(p for p in set(files) | overlay.keys() if p.endswith(".c"))
        config = dict(
            flags=recipe["flags"],
            forbidden=recipe["forbidden"],
            units=units,
            injected=list(overlay),
        )
        script = Path(__file__).with_name("c_build.py").read_text()
        result = execute(
            name, ["python3", "-I", "-c", script], 30, json.dumps(config).encode()
        )
        if result.code == 2:
            return failure("Forbidden functions", "Forbidden function referenced")
    elif "build" in recipe:
        result = execute(name, recipe["build"], 30)
    else:
        return None
    if result.failure or result.code:
        return failure("Compilation", result.failure or "Build failed")
    return None


def compare(case, result):
    row = dict(label=case["name"], weight=case.get("weight", 1), passed=False)
    if result.failure:
        row["verdict"] = result.failure
    elif any(
        x in result.diagnostic
        for x in (
            "ERROR: AddressSanitizer:",
            "ERROR: LeakSanitizer:",
            "AddressSanitizer:DEADLYSIGNAL",
        )
    ):
        row["verdict"] = "Memory error or leak"
    elif result.code != case.get("exit", 0):
        row["verdict"] = "Wrong exit code"
    else:
        for key, actual in (("stdout", result.output), ("stderr", result.diagnostic)):
            expected = case.get(key, "")
            if expected != actual:
                row["verdict"] = "Different " + key
                if not case.get("private"):
                    row["diff"] = diff(expected, actual)
                break
        else:
            row.update(passed=True, verdict="Passed")
    return row


class Rejected(Exception):
    """A failed prerequisite ends this evaluation."""


def assess(recipe, files):
    if "files" in recipe and set(recipe["files"]) != set(files):
        return failure("File layout", "Missing or unexpected files")
    tree = set(files) | recipe.get("workspace", {}).keys()
    if any(parent.as_posix() in tree for name in tree for parent in Path(name).parents):
        return failure("File layout", "File conflicts with a required directory")
    report = []
    commands = 0
    budget = 0

    def handle(message):
        nonlocal commands, budget
        op = message["op"]
        if op == "fail":
            raise Rejected(failure(message["name"], message["reason"]))
        if op == "style":
            issue = style(files, recipe.get("rules", {}))
            if issue:
                raise Rejected(failure("Coding rules", issue))
            if "check" in recipe:
                result = execute(name, recipe["check"], 10, user=10001)
                if result.failure or result.code:
                    raise Rejected(
                        failure("Coding rules", result.failure or "Check failed")
                    )
            return
        if op in ("gcc", "build"):
            config = recipe if op == "gcc" else {"build": message["command"]}
            require(
                config.get("compiler") == "gcc"
                or (op == "build" and arguments(config["build"]) and config["build"]),
                "invalid build",
            )
            failed = prepare(name, config, files)
            if failed:
                raise Rejected(failed)
            return
        if op in ("test", "check"):
            number(message["weight"], 1, 100)
            require(
                isinstance(message["name"], str) and 0 < len(message["name"]) <= 200,
                "invalid check label",
            )
        if op == "test":
            number(message["exit"], 0, 123)
            require(
                type(message["private"]) is bool
                and arguments([message["stdout"], message["stderr"]]),
                "invalid expected streams or privacy",
            )
        if op == "check":
            passed = message["passed"] is True
            report.append(
                dict(
                    label=message["name"],
                    passed=passed,
                    weight=message["weight"],
                    verdict="Passed" if passed else "Failed",
                )
            )
            return
        require(op in ("test", "run"), "unknown grading request")
        command = message["command"]
        args = message["args"]
        require(arguments(command) and command and arguments(args), "invalid command")
        seconds = message["seconds"]
        number(seconds, 1, 30)
        commands += 1
        budget += seconds
        require(commands <= 100 and budget <= 900, "test budget exceeded")
        result = execute(
            name,
            command + args,
            seconds,
            message["stdin"].encode(),
            user=20000 + commands,
        )
        if op == "run":
            return dict(
                stdout=result.output,
                stderr=result.diagnostic,
                code=result.code,
                failure=result.failure,
            )
        row = compare(message, result)
        report.append(row)
        return row["passed"]

    with sandbox(recipe, files) as name:
        try:
            if "suite" in recipe:
                drive(name, recipe, files, handle)
            else:
                # Earlier submission snapshots only contain declarative cases.
                if issue := style(files, recipe.get("rules", {})):
                    return failure("Coding rules", issue)
                failed = prepare(name, recipe, files)
                if failed:
                    return failed
                for i, case in enumerate(recipe["cases"]):
                    result = execute(
                        name,
                        recipe["run"] + case.get("args", []),
                        case.get("seconds", recipe["seconds"]),
                        case.get("stdin", "").encode(),
                        user=20000 + i,
                    )
                    report.append(compare(case, result))
        except Rejected as exc:
            return exc.args[0]
    require(report, "tests/main.py did not report any tests")
    total = sum(r["weight"] for r in report)
    earned = sum(r["weight"] for r in report if r["passed"])
    return 100 * earned // total, report


def check_solution(task, folder):
    score, checks = assess(materialize(task["recipe"]), sources(local(folder)))
    for row in checks:
        print(row["label"], row["verdict"])
    print(f"Score {score}%")
    return score
