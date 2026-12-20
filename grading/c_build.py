"""Executed inside the GCC image. Compile each translation unit once."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path


def build(config):
    flags = config["flags"]
    forbidden = set(config["forbidden"])
    with tempfile.TemporaryDirectory() as tmp:
        objects = []
        for i, source in enumerate(config["units"]):
            obj = str(Path(tmp) / f"{i}.o")
            subprocess.run(
                ["gcc", *flags, "-I.", "-c", "./" + source, "-o", obj], check=True
            )
            objects.append(obj)
            if forbidden and source not in config["injected"]:
                symbols = subprocess.check_output(["nm", "-u", obj], text=True)
                if forbidden.intersection(
                    line.split()[-1] for line in symbols.splitlines() if line.strip()
                ):
                    return 2
        subprocess.run(["gcc", *flags, *objects, "-o", "answer"], check=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(build(json.load(sys.stdin)))
    except subprocess.CalledProcessError:
        sys.exit(1)
