"""One disposable, unprivileged container per case. Scoring stays on the host."""

import io
import os
import selectors
import shlex
import subprocess
import tarfile
import tempfile
import time
import uuid


def pack(stream, files, stdin):
    with tarfile.open(fileobj=stream, mode="w") as archive:
        for path, text in [
            ("input", stdin),
            *(("src/" + p, v) for p, v in files.items()),
        ]:
            info = tarfile.TarInfo(path)
            body = text.encode()
            info.size = len(body)
            archive.addfile(info, io.BytesIO(body))
    stream.seek(0)


def bounded(command, stream, seconds):
    outputs = [bytearray(), bytearray()]
    with (
        subprocess.Popen(
            command, stdin=stream, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        ) as proc,
        selectors.DefaultSelector() as selector,
    ):
        try:
            selector.register(proc.stdout, selectors.EVENT_READ, outputs[0])
            selector.register(proc.stderr, selectors.EVENT_READ, outputs[1])
            until = time.monotonic() + seconds
            while selector.get_map():
                remaining = until - time.monotonic()
                if remaining <= 0:
                    return "Time limit", "", ""
                for key, _ in selector.select(remaining):
                    block = os.read(key.fd, 8192)
                    if not block:
                        selector.unregister(key.fileobj)
                    key.data.extend(block)
                    if len(key.data) > 32768:
                        return "Output limit", "", ""
            proc.wait(timeout=5)
            return "", *(x.decode(errors="replace").replace("\0", "�") for x in outputs)
        finally:
            if proc.poll() is None:
                proc.kill()


def docker(*args):
    return subprocess.check_output(["docker", *args], timeout=20, text=True).strip()


def sandbox(spec, files, stdin):
    name = "evalops-" + uuid.uuid4().hex
    memory = str(spec["memory"]) + "m"
    # Trusted profile commands only. Neither paths nor input enter shell source.
    script = "set -e; tar xf -; cd src; "
    if spec.get("build"):
        script += shlex.join(spec["build"]) + " >&2; "
    script += "exec " + shlex.join(spec["run"]) + " < ../input"
    docker(
        "create",
        "--name",
        name,
        "--pull=never",
        "-i",
        "--network=none",
        "--read-only",
        "--user=65534:65534",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--pids-limit=64",
        "--cpus=1",
        "--memory=" + memory,
        "--memory-swap=" + memory,
        "--ulimit",
        "core=0",
        "--ulimit",
        "nofile=128:128",
        "--log-driver=none",
        "--tmpfs",
        "/work:rw,exec,nosuid,nodev,size=32m,mode=1777",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777",
        "-w",
        "/work",
        "--entrypoint",
        "/usr/bin/timeout",
        spec["image"],
        "-s",
        "KILL",
        str(spec["timeout"]),
        "sh",
        "-c",
        script,
    )
    try:
        with tempfile.TemporaryFile() as stream:
            pack(stream, files, stdin)
            error, out, err = bounded(
                ["docker", "start", "-ai", name], stream, spec["timeout"] + 4
            )
        if error:
            return error, "", ""
        status = docker(
            "inspect",
            "--format",
            "{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}",
            name,
        )
        state, code, oom = status.split()
        if state != "exited":
            raise RuntimeError("Container did not finish")
        if oom == "true":
            error = "Memory limit"
        elif code in ("124", "137"):
            error = "Time limit or killed"
        elif code != "0":
            error = "Build or runtime error"
        return error, out, err
    finally:
        docker("rm", "-f", name)


def grade(spec, files):
    report = []
    earned = total = 0
    for test in spec["tests"]:
        error, out, err = sandbox(spec, files, test.get("input", ""))
        passed = not error and out.rstrip("\r\n") == test["output"].rstrip("\r\n")
        points = test.get("points", 1)
        total += points
        if passed:
            earned += points
        row = dict(
            name=test["name"],
            points=points,
            passed=passed,
            status=error or ("Passed" if passed else "Wrong output"),
        )
        if not passed and not test.get("hidden"):
            row.update(expected=test["output"], actual=out[:2048], details=err[:2048])
        report.append(row)
    return earned * 100 // total, report
