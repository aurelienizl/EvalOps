from pathlib import Path

import evalops as lab
from standard import prepare

prepare(["christmas_tree.c"], functions=["printf"])

lab.test("Exact picture", stdout=Path("output.txt").read_text())
