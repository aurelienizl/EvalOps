"""One disposable container per evaluation. Private tests and the build use separate UIDs."""

import base64
import io
import os
import selectors
import subprocess
import tarfile
import tempfile
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import PurePosixPath


@dataclass(frozen=True)
class Result:
    failure: str = ""
    output: str = ""
    diagnostic: str = ""
    code: int = 0


def archive(files):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as bundle:
        for path, body in files.items():
            blob = body.encode() if isinstance(body, str) else body
            header = tarfile.TarInfo(path)
            header.size = len(blob)
            header.mode = 0o644
            bundle.addfile(header, io.BytesIO(blob))
    return stream.getvalue()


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
    code = process.wait(timeout=4)
    if code < 0:
        raise RuntimeError("Docker execution failed")
    if code in (124, 137):
        return Result("Time limit or killed")
    try:
        out, err = (b.decode() for b in buffers)
    except UnicodeDecodeError:
        return Result("Invalid UTF-8 output")
    return Result("", out, err, code)


def execute(name, command, seconds, stdin=b"", user=10000):
    args = [
        "docker",
        "exec",
        "-i",
        "--user",
        f"{user}:{user}",
        name,
        "/usr/bin/timeout",
        "-s",
        "KILL",
        str(seconds),
        *command,
    ]
    with tempfile.TemporaryFile() as stream:
        stream.write(stdin)
        stream.seek(0)
        with subprocess.Popen(
            args, stdin=stream, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        ) as proc:
            try:
                result = drain(proc, seconds + 5)
                if result.code in (125, 126, 127):
                    # An ordinary program can exit with these codes too.
                    state = subprocess.check_output(
                        ["docker", "inspect", "-f", "{{.State.Running}}", name],
                        timeout=5,
                    )
                    if state.strip() != b"true":
                        raise RuntimeError("Sandbox unavailable")
                return result
            finally:
                if proc.poll() is None:
                    proc.kill()


@contextmanager
def sandbox(recipe, files):
    name = "lab-case-" + uuid.uuid4().hex
    memory = f"{recipe['memory']}m"
    lifetime = 1560
    args = [
        "docker",
        "run",
        "-d",
        "--init",
        "--rm",
        "--name",
        name,
        "--label",
        "evalops.case=1",
        "--pull=never",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=10000:10000",
        "--cpus=1",
        "--pids-limit=64",
        "--memory=" + memory,
        "--memory-swap=" + memory,
        "--ulimit",
        "nofile=128:128",
        "--ulimit",
        "core=0",
        "--tmpfs",
        "/work:exec,nosuid,nodev,size=48m,mode=755,uid=10000,gid=10000",
        "--tmpfs",
        "/suite:noexec,nosuid,nodev,size=24m,mode=700,uid=11000,gid=11000",
        "--tmpfs",
        "/tmp:noexec,nosuid,nodev,size=16m,mode=1777",
        "--log-driver=none",
        "-w",
        "/work",
        "-e",
        "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1:exitcode=99",
        "--entrypoint=/bin/sleep",
        recipe["image"],
        str(lifetime),
    ]
    try:
        subprocess.run(args, check=True, stdout=subprocess.DEVNULL, timeout=20)
        # Overlay in memory before extracting. A student cannot replace teacher files.
        workspace = {
            path: base64.b64decode(blob)
            for path, blob in recipe.get("workspace", {}).items()
        }
        # A file/directory collision must not prevent the teacher's layout check.
        # The suite still sees every original path via lab.files.
        directories = {str(p) for f in workspace for p in PurePosixPath(f).parents}
        merged = {
            f: body
            for f, body in files.items()
            if f not in directories
            and not any(str(p) in workspace for p in PurePosixPath(f).parents)
        }
        merged.update(workspace)
        result = execute(name, ["tar", "-xf", "-"], 10, archive(merged))
        if result.failure or result.code:
            raise RuntimeError("Could not stage project")
        yield name
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=15)
