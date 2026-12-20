"""The grading policy has no Django, Git or database dependency."""

import json
from pathlib import Path

from .content import local, materialize, sources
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


def prepare(name, recipe):
    if "check" in recipe:
        result = execute(name, recipe["check"], 10, user=10001)
        if result.failure or result.code:
            return failure("Coding rules", result.failure or "Check failed")
    if "compiler" in recipe:
        overlay = recipe["overlay"]
        units = sorted(
            p for p in set(recipe["files"]) | overlay.keys() if p.endswith(".c")
        )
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


def assess(recipe, files):
    if "files" in recipe and set(recipe["files"]) != set(files):
        return failure("File layout", "Missing or unexpected files")
    violation = style(files, recipe.get("rules", {}))
    if violation:
        return failure("Coding rules", violation)
    report = []
    with sandbox(recipe, files) as name:
        failed = prepare(name, recipe)
        if failed:
            return failed
        for i, case in enumerate(recipe["cases"]):
            # Each test has a distinct unprivileged user. Only the build user owns /work.
            result = execute(
                name,
                recipe["run"] + case.get("args", []),
                case.get("seconds", recipe["seconds"]),
                case.get("stdin", "").encode(),
                user=20000 + i,
            )
            report.append(compare(case, result))
    total = sum(r["weight"] for r in report)
    earned = sum(r["weight"] for r in report if r["passed"])
    return 100 * earned // total, report


def check_solution(task, folder):
    score, checks = assess(materialize(task["recipe"]), sources(local(folder)))
    for row in checks:
        print(row["label"], row["verdict"])
    print(f"Score {score}%")
    return score
