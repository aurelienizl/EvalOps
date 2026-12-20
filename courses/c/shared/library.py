"""Exercise the submitted build in a private copy under a runtime UID."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

opt = json.load(sys.stdin)
with tempfile.TemporaryDirectory() as tmp:
    for name in opt["paths"]:
        path = Path(tmp) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(name, path)

    def make(*args):
        subprocess.run(["make", *args], cwd=tmp, check=True)

    if opt["library"] == "fifo":
        make()
        assert (Path(tmp) / "libfifo.a").is_file()
    make("library")
    archive = "lib" + opt["library"] + ".a"
    symbols = subprocess.check_output(
        ["nm", "-g", "--defined-only", archive], cwd=tmp, text=True
    )
    assert set(opt["symbols"]) <= {
        line.split()[-1] for line in symbols.splitlines() if len(line.split()) == 3
    }
    if opt["library"] != "vector":
        make("clean")
        assert not any(
            p.is_file() and str(p.relative_to(tmp)) not in opt["paths"]
            for p in Path(tmp).rglob("*")
        )
