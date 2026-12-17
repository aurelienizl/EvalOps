"""Language-neutral stdin/stdout grading. No expected output goes into a sandbox."""

import io
import json
import os
import selectors
import shlex
import subprocess
import tarfile
import tempfile
import time
import uuid
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    failure: str = ""
    output: str = ""
    diagnostic: str = ""


def archive(stream, files, stdin):
    with tarfile.open(fileobj=stream, mode="w") as bundle:

        def add(name, value):
            blob = value.encode()
            header = tarfile.TarInfo(name)
            header.size = len(blob)
            bundle.addfile(header, io.BytesIO(blob))

        add("stdin", stdin)
        for path, body in files.items():
            add("project/" + path, body)
    stream.seek(0)


def drain(process, budget):
    deadline = time.monotonic() + budget
    buffers = [bytearray(), bytearray()]
    with selectors.DefaultSelector() as selector:
        for fd, buf in zip((process.stdout, process.stderr), buffers, strict=True):
            selector.register(fd, selectors.EVENT_READ, buf)
        while selector.get_map():
            left = deadline - time.monotonic()
            if left <= 0:
                return Result("Time limit")
            for key, _ in selector.select(left):
                block = os.read(key.fd, 4096)
                if not block:
                    selector.unregister(key.fileobj)
                key.data.extend(block)
                if len(key.data) > 32768:
                    return Result("Output limit")
    return Result(
        "", *(b.decode(errors="replace").replace("\x00", "�") for b in buffers)
    )


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True, timeout=20).strip()


def execute(recipe, case, files):
    name = "lab-case-" + uuid.uuid4().hex
    memory = f"{recipe['memory']}m"
    # Shell syntax only comes from trusted teacher profiles, never filenames or test input.
    commands = ["set -e", "tar -xf -", "cd project"]
    if recipe.get("build"):
        commands.append(shlex.join(recipe["build"]) + " >&2")
    commands.append(
        "exec " + shlex.join(recipe["run"] + case.get("args", [])) + " < ../stdin"
    )
    args = [
        "docker",
        "run",
        "--name",
        name,
        "--label",
        "evalops.case=1",
        "--pull=never",
        "-i",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=65534:65534",
        "--cpus=1",
        "--pids-limit=64",
        "--memory=" + memory,
        "--memory-swap=" + memory,
        "--ulimit",
        "nofile=128:128",
        "--ulimit",
        "core=0",
        "--tmpfs",
        "/work:exec,nosuid,nodev,size=48m,mode=1777",
        "--tmpfs",
        "/tmp:noexec,nosuid,nodev,size=16m,mode=1777",
        "--log-driver=none",
        "-w",
        "/work",
        "--entrypoint=/usr/bin/timeout",
        recipe["image"],
        "-s",
        "KILL",
        str(recipe["seconds"]),
        "sh",
        "-c",
        "\n".join(commands),
    ]
    with tempfile.TemporaryFile() as stream:
        archive(stream, files, case.get("stdin", ""))
        try:
            with subprocess.Popen(
                args, stdin=stream, stdout=subprocess.PIPE, stderr=subprocess.PIPE
            ) as proc:
                try:
                    result = drain(proc, recipe["seconds"] + 5)
                    if result.failure:
                        return result
                    proc.wait(timeout=4)
                finally:
                    if proc.poll() is None:
                        proc.kill()
            state = json.loads(docker("inspect", "--format", "{{json .State}}", name))
            if state["Status"] != "exited" or state["Error"]:
                raise RuntimeError("Sandbox unavailable")
            if state["OOMKilled"]:
                return Result("Memory limit")
            if state["ExitCode"] in (124, 137):
                return Result("Time limit or killed")
            if state["ExitCode"]:
                return Result("Build or program error", diagnostic=result.diagnostic)
            return result
        finally:
            subprocess.run(
                ["docker", "rm", "-f", name], capture_output=True, timeout=15
            )


def assess(recipe, files):
    earned = total = 0
    report = []
    for case in recipe["cases"]:
        result = execute(recipe, case, files)
        passed = not result.failure and result.output.rstrip("\r\n") == case[
            "stdout"
        ].rstrip("\r\n")
        weight = case.get("weight", 1)
        total += weight
        if passed:
            earned += weight
        row = dict(
            label=case["name"],
            weight=weight,
            passed=passed,
            verdict=result.failure or ("Passed" if passed else "Different output"),
        )
        if not passed and not case.get("private"):
            row.update(
                example=True,
                expected=case["stdout"],
                actual=result.output[:3000],
                diagnostic=result.diagnostic[:3000],
            )
        report.append(row)
    return 100 * earned // total, report
