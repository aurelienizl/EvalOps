"""Combine the course's shared checks, private cases, and a custom test."""

import evalops as lab
from standard import prepare

prepare(
    ["include/length.h", "src/length.c"],
    forbidden=["strlen", "strnlen"],
    rules=dict(max_line_length=100, no_tabs=True, no_trailing_whitespace=True),
)
lab.test("Empty string", args=[""], stdout="0\n")
lab.test("Spaces", args=["a b c"], stdout="5\n", seconds=1)
lab.test("Punctuation", args=["Hello!"], stdout="6\n", private=True)
lab.test(
    "Diagnostic stream", args=["abcd", "diagnostic"], stdout="", stderr="4\n", exit=2
)
text = "a" * lab.settings["long_length"]
lab.test("Long input", args=[text], stdout=f"{len(text)}\n", private=True)
