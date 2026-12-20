from standard import cases, prepare

prepare(
    ["Makefile"],
    functions=["malloc", "calloc", "realloc", "free", "printf", "puts", "putchar"],
    library="vector",
    flexible=True,
    symbols=[
        "vector_init",
        "vector_destroy",
        "vector_resize",
        "vector_append",
        "vector_print",
        "vector_reset",
        "vector_insert",
        "vector_remove",
    ],
)
cases(
    "Initial capacity",
    "Growth",
    "Resize preservation",
    "Truncation",
    "Insertion boundaries",
    "Invalid indices",
    "Remove and shrink",
    "Reset",
    ("Empty output", "\n\n"),
    ("Delimited output", "1,-2,3,4\n"),
    "Mixed operations",
    "Allocation failure",
)
