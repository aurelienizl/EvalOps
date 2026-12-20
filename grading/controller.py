"""Run teacher Python in the course container, isolated from the worker and student UID."""

import base64
import json
import socket
import subprocess
from pathlib import Path

from .sandbox import archive, execute

TEACHER = 11000
BOOTSTRAP = """
import sys, runpy
sys.path[:0] = ['/suite', '/suite/tests', '/suite/shared']
import evalops
runpy.run_path('/suite/tests/main.py', run_name='__main__')
evalops._request('done')
"""


def drive(name, recipe, files, handle):
    config = {k: v for k, v in recipe.items() if k not in ("suite", "workspace")}
    private = {p: base64.b64decode(b) for p, b in recipe["suite"].items()}
    private["input.json"] = json.dumps({"config": config, "files": files})
    private["evalops.py"] = Path(__file__).with_name("evalops.py").read_text()
    result = execute(
        name, ["tar", "-C", "/suite", "-xf", "-"], 10, archive(private), user=TEACHER
    )
    if result.code or result.failure:
        raise RuntimeError("Could not stage private tests")
    args = [
        "docker",
        "exec",
        "-i",
        "-w",
        "/suite/tests",
        "--user",
        f"{TEACHER}:{TEACHER}",
        name,
        "/usr/bin/timeout",
        "-s",
        "KILL",
        "1500",
        "python3",
        "-I",
        "-B",
        "-c",
        BOOTSTRAP,
    ]
    # Only the teacher process has this bidirectional channel. Student stdout
    # is collected separately by execute() and is always treated as data.
    worker, child = socket.socketpair()
    with worker, child, subprocess.Popen(args, stdin=child, stdout=child) as proc:
        child.close()
        worker.settimeout(20)
        try:
            with worker.makefile("rb") as reader:
                for _ in range(250):
                    line = reader.readline(2**21)
                    if not line.endswith(b"\n"):
                        raise RuntimeError("Teacher script stopped without a report")
                    message = json.loads(line)
                    if message["op"] == "done":
                        worker.sendall(b"null\n")
                        if proc.wait(timeout=5):
                            raise RuntimeError("Test controller failed")
                        return
                    reply = handle(message)
                    worker.sendall(json.dumps(reply).encode() + b"\n")
                raise RuntimeError("Too many grading requests")
        finally:
            if proc.poll() is None:
                proc.kill()
