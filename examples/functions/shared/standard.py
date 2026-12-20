"""Shared checks for C exercises."""

import evalops as lab

FLAGS = [
    "-std=c99",
    "-Wall",
    "-Wextra",
    "-Werror",
    "-pedantic",
    "-fsanitize=address",
    "-fno-omit-frame-pointer",
    "-fno-builtin",
    "-no-pie",
]


def prepare(paths, *, forbidden=(), rules=None):
    lab.architecture(paths)
    if rules:
        lab.style(**rules)
    lab.gcc(FLAGS, forbidden=forbidden)
    lab.program(["./answer"])
