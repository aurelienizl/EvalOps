from standard import cases, prepare

prepare(
    ["hash_map.c"],
    functions=[
        "malloc",
        "realloc",
        "calloc",
        "free",
        "printf",
        "puts",
        "putchar",
        "strcmp",
        "hash",
    ],
    headers=["stdbool.h"],
)
cases(
    "Empty map",
    "Collision chain",
    "Equal keys and updates",
    "Remove middle and ends",
    ("Bucket order", "TARAN: W\nACU: 51, SKI: winter\nC: 42\n42: life\n"),
    "Allocation failure",
    "Repeated insertions",
)
