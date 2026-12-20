from standard import cases, prepare

prepare(["simple_fnmatch.c"])
cases(
    "Empty inputs",
    "One character",
    "Star consumes zero or more",
    "Backtracking",
    "Escapes",
    "Path punctuation",
    "Mixed patterns",
)
