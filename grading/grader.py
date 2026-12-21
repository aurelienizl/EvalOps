"""Bound execution and aggregate the results declared by a teacher suite."""

from .content import arguments, local, materialize, number, require, sources
from .controller import drive
from .sandbox import execute, sandbox


class Rejected(Exception):
    """A teacher-defined prerequisite failed."""


def assess(recipe, files):
    report = []
    feedback = {}
    commands = budget = 0

    def handle(message):
        nonlocal commands, budget
        op = message["op"]
        if op == "feedback":
            for key in ("errors", "warnings"):
                lines = message[key]
                require(
                    isinstance(lines, list)
                    and len(lines) <= 10
                    and all(isinstance(s, str) and len(s) <= 600 for s in lines),
                    "invalid feedback",
                )
                feedback[key] = lines
            return
        if op in ("check", "fail"):
            label = message["name"]
            require(
                isinstance(label, str) and 0 < len(label) <= 200, "invalid check label"
            )
            if op == "fail":
                raise Rejected(label, message["reason"])
            number(message["weight"], 1, 100)
            row = dict(
                label=label,
                passed=message["passed"] is True,
                weight=message["weight"],
                verdict=message["verdict"],
            )
            if message.get("difference"):
                row["diff"] = message["difference"]
            report.append(row)
            return
        require(op in ("build", "run"), "unknown grading request")
        command = message["command"]
        require(arguments(command) and command, "invalid command")
        seconds = message["seconds"]
        number(seconds, 1, 30)
        commands += 1
        budget += seconds
        require(commands <= 120 and budget <= 1200, "execution budget exceeded")
        result = execute(
            name,
            command,
            seconds,
            message["stdin"].encode(),
            user=10000 if op == "build" else 20000 + commands,
        )
        return dict(
            stdout=result.output,
            stderr=result.diagnostic,
            code=result.code,
            failure=result.failure,
        )

    with sandbox(recipe, files) as name:
        try:
            status = drive(name, recipe, files, handle)
        except Rejected as exc:
            label, reason = exc.args
            return 0, [dict(label=label, passed=False, verdict=reason, **feedback)]
    if recipe.get("entrypoint", "").endswith(".sh") and (status or not report):
        report = [
            dict(
                label="Test suite",
                passed=status == 0,
                weight=1,
                verdict="Failed" if status else "Passed",
            )
        ]
    require(report, "entrypoint did not report any tests")
    report[0].update(feedback)
    total = sum(r["weight"] for r in report)
    earned = sum(r["weight"] for r in report if r["passed"])
    return 100 * earned // total, report


def check_solution(task, folder):
    score, checks = assess(materialize(task["recipe"]), sources(local(folder)))
    for row in checks:
        for key in ("errors", "warnings"):
            for message in row.get(key, []):
                print(key, message)
        print(row["label"], row["verdict"])
    print(f"Score {score}%")
    return score
