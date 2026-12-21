"""Runs as build user in the sandbox. Never execute submitted code here."""

import json
import subprocess
import sys
import tempfile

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


flags = "-std=c99 -pedantic -Werror -Wall -Wextra -Wvla -Wstrict-prototypes -fno-builtin -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie -iquote .".split()
with tempfile.TemporaryDirectory() as tmp:
    objects = []
    for i, path in enumerate(units):
        obj = f"{tmp}/{i}.o"
        run(10, "gcc", *flags, "-c", "./" + path, "-o", obj)
        objects.append(obj)
    # Run course checks in an isolated interpreter before any teacher code is linked.
    style = subprocess.run(
        [sys.executable, "-I", "-c", opt["checker"], "--stdin"],
        input=json.dumps(
            dict(
                config=opt["style"],
                paths=files,
                injected=opt["injected"],
                headers=sorted(headers),
            )
        ),
        text=True,
    )
    if style.returncode:
        sys.exit(style.returncode)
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
