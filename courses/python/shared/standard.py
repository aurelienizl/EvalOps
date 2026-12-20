"""Shared checks for Python exercises."""

import evalops as lab


def prepare(paths):
    lab.architecture(paths)
    lab.program(["python", "-B", "main.py"])
