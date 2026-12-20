"""Runs as build user in the sandbox. Never execute submitted code here."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

opt = json.load(sys.stdin)
files = opt["paths"]
units = [p for p in files if p.endswith(".c")]
allowed = set(opt["functions"])
headers = {"err.h", "errno.h", "assert.h", "stddef.h", *opt["headers"]}
for names, header in [
    ({"malloc", "calloc", "free", "realloc", "atoi"}, "stdlib.h"),
    ({"printf", "puts", "putchar"}, "stdio.h"),
    ({"strcmp"}, "string.h"),
    ({"read", "write"}, "unistd.h"),
]:
    if names & allowed:
        headers.add(header)


def run(stage, *cmd, stdin=None):
    process = subprocess.run(cmd, input=stdin, stdout=subprocess.PIPE, text=True)
    if process.returncode:
        sys.exit(stage)
    return process.stdout


def check(ok, stage=12):
    if not ok:
        sys.exit(stage)


def lint(path):
    text = Path(path).read_text()
    check(
        text.endswith("\n")
        and not text.startswith("\n")
        and "\n\n\n" not in text
        and "\r" not in Path(path).read_bytes().decode()
    )
    check(
        not re.search(
            r"clang-format\s+off|NOLINT|__builtin_|__attribute__|__asm__|\b_Pragma\b",
            text,
        )
    )
    stripped = re.sub(
        r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
        lambda m: " " if m[0].startswith("/") else m[0],
        text,
        flags=re.S,
    )
    local = {p for p in files + opt["injected"] if p.endswith(".h")}
    for line in stripped.replace("\\\n", "").splitlines():
        if re.match(r"\s*#\s*include", line):
            matched = re.fullmatch(r'\s*#\s*include\s*(?:<([^>]+)>|"([^"]+)")\s*', line)
            check(
                matched
                and (
                    matched[1] in headers
                    or matched[2] in local
                    or matched[2] in headers
                    or (matched[2] and str(Path(path).parent / matched[2]) in local)
                ),
                13,
            )
        check(not re.match(r"\s*#\s*(pragma|line|undef)\b", line), 13)
    if path.endswith(".h"):
        guard = re.sub("[^A-Z0-9]+", "_", Path(path).name.upper())
        check(
            re.search(
                r"^\s*#\s*ifndef\s+(\w*" + guard + r"\w*)\s*#\s*define\s+\1\b", stripped
            )
        )
    check(not re.search(r"\b(goto|asm)\b|\btypedef\s+(struct|union)\b", stripped))


def walk(n):
    yield n
    for child in n.get("inner", []):
        yield from walk(child)


def inspect_ast(path):
    root = json.loads(
        run(
            12,
            "clang-14",
            "-std=c99",
            "-iquote",
            ".",
            "-x",
            "c",
            "-Xclang",
            "-ast-dump=json",
            "-fsyntax-only",
            "./" + path,
        )
    )
    data = Path(path).read_bytes()
    count = exports = 0
    for node in root["inner"]:
        loc = node.get("loc", {})
        if "includedFrom" in loc or "offset" not in loc:
            continue
        if node["kind"] == "VarDecl" and node.get("storageClass") not in (
            "static",
            "extern",
        ):
            exports += 1
        if node["kind"] != "FunctionDecl":
            continue
        parts = node.get("inner", [])
        check(sum(p["kind"] == "ParmVarDecl" for p in parts) <= 4)
        for body in parts:
            if body["kind"] != "CompoundStmt":
                continue
            count += 1
            r = body["range"]
            if "offset" in r["begin"] and "offset" in r["end"]:
                source = data[r["begin"]["offset"] + 1 : r["end"]["offset"]]
                source = re.sub(rb"/\*.*?\*/|//[^\n]*", b"", source, flags=re.S)
                check(sum(bool(line.strip()) for line in source.splitlines()) <= 60)
            for x in walk(body):
                check(x.get("kind") not in ("GotoStmt", "GCCAsmStmt"))
                if x.get("kind") == "CStyleCastExpr":
                    # System header macros such as NULL and assert contain casts.
                    origin = x["range"]["begin"].get("spellingLoc", {})
                    check("includedFrom" in origin)
                if x.get("kind") == "DeclStmt":
                    check(len(x.get("inner", [])) <= 1)
    check(count <= 10 and exports <= 1)


flags = "-std=c99 -pedantic -Werror -Wall -Wextra -Wvla -Wstrict-prototypes -fno-builtin -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie -iquote .".split()
with tempfile.TemporaryDirectory() as tmp:
    objects = []
    for i, path in enumerate(units):
        obj = f"{tmp}/{i}.o"
        run(10, "gcc", *flags, "-c", "./" + path, "-o", obj)
        objects.append(obj)
    fmt = Path(tmp) / "format"
    fmt.write_text(opt["format"])
    for path in files:
        if path.endswith((".c", ".h")):
            lint(path)
            if path.endswith(".h"):
                inspect_ast(path)
            run(
                11,
                "clang-format-14",
                "--style=file:" + str(fmt),
                "--dry-run",
                "--Werror",
                "./" + path,
            )
    for path in units:
        inspect_ast(path)
        run(
            12,
            "clang-tidy-14",
            "-quiet",
            "--warnings-as-errors=*",
            "-checks=-*,readability-isolate-declaration,readability-function-size,bugprone-suspicious-semicolon",
            '-config={CheckOptions: [{key: readability-function-size.ParameterThreshold, value: "4"}]}',
            "./" + path,
            "--",
            "-std=c99",
            "-iquote",
            ".",
        )
    if opt["prototypes"]:
        probe = []
        for line in opt["prototypes"].splitlines():
            if line.startswith("#include"):
                probe.append(line)
            else:
                name = line.split("(")[0].split()[-1].strip("*")
                probe.extend([f"enum {{ check_{name} = sizeof(&{name}) }};", line])
        run(15, "gcc", *flags, "-fsyntax-only", "-x", "c", "-", stdin="\n".join(probe))
    symbols = run(10, "nm", "-g", *objects).splitlines()
    declared = {line.split()[-1] for line in symbols if len(line.split()) == 3}
    for line in symbols:
        if line.strip().startswith("U "):
            name = line.split()[-1]
            check(
                name
                in declared
                | allowed
                | {"__assert_fail", "__errno_location", "_GLOBAL_OFFSET_TABLE_"}
                or name.startswith(("__asan_", "__ubsan_")),
                14,
            )
    for file in opt["injected"]:
        if file.endswith(".c"):
            objects.append("./" + file)
    if opt["driver"]:
        if "malloc" in allowed:
            objects += ["-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc"]
        objects += ["-x", "c", "-"]
    run(16, "gcc", *flags, *objects, "-o", "answer", stdin=opt["driver"])
