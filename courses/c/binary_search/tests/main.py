from standard import cases, prepare

prepare(["binary_search.c"])
cases(
    "Empty range",
    "Singleton",
    "Extremes",
    "Even and odd sizes",
    "Gaps",
    "Repeated values",
    "Large sorted data",
)
