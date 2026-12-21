"""One pipeline for programs, individual translation units and static libraries."""

import json
from pathlib import Path

import evalops as lab

HERE = Path(__file__).parent
STAGES = {
    10: "Compilation",
    11: "Clang format",
    12: "Coding style",
    13: "Headers",
    14: "External functions",
    15: "Header interface",
    16: "Linking",
}


def prepare(
    required,
    functions=(),
    *,
    library=None,
    flexible=False,
    headers=(),
    prototypes="",
    symbols=(),
):
    paths = set(lab.files).difference(lab.injected)
    if flexible:
        valid = "Makefile" in paths and any(p.endswith(".c") for p in paths)
        valid &= all(p == "Makefile" or p.endswith((".c", ".h")) for p in paths)
        lab.gate("File layout", valid, "Expected Makefile and C sources")
    else:
        lab.gate("File layout", paths == set(required), "Missing or unexpected files")
    options = dict(
        paths=sorted(paths),
        functions=functions,
        headers=headers,
        prototypes=prototypes,
        checker=(HERE / "style.py").read_text(),
        style={
            name: (HERE / name).read_text()
            for name in ("style.yml", "clang-tidy.yml", "clang-format")
        },
        driver=Path("driver.c").read_text() if Path("driver.c").exists() else "",
        injected=list(lab.injected),
    )
    if "malloc" in functions and options["driver"]:
        options["driver"] = (HERE / "alloc.c").read_text() + "\n" + options["driver"]
    result = lab.build(
        ["python3", "-I", "-c", (HERE / "compile_suite.py").read_text()],
        stdin=json.dumps(options),
        required=False,
    )
    if not result.failure and result.stdout:
        messages = json.loads(result.stdout)
        if messages["errors"] or messages["warnings"]:
            lab.feedback(**messages)
    if result.failure or result.code:
        if result.code not in STAGES and not result.failure:
            raise RuntimeError("C toolchain failed: " + result.stderr[-500:])
        lab.gate(
            STAGES.get(result.code, "Compilation"),
            False,
            result.failure or "Check failed",
        )
    if library:
        # Never let an untrusted make recipe write into the graded build.
        result = lab.run(
            ["python3", "-I", "-c", (HERE / "library.py").read_text()],
            stdin=json.dumps(
                dict(
                    library=library,
                    symbols=symbols,
                    paths=list(set(lab.files) | set(options["injected"])),
                )
            ),
            seconds=15,
        )
        lab.gate(
            "Makefile",
            not result.failure and not result.code,
            "Library or clean target failed",
        )
    lab.program(["./answer"])


def cases(*names):
    for i, case in enumerate(names):
        label, expected = (case, "") if isinstance(case, str) else case
        lab.test(
            label, args=[str(i), str(lab.rng.randrange(1, 2**31))], stdout=expected
        )
