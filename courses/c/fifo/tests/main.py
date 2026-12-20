from standard import cases, prepare

prepare(
    ["Makefile", "fifo_access.c", "fifo_setup_destroy.c"],
    functions=["calloc", "free", "malloc", "printf", "putchar", "puts"],
    library="fifo",
    symbols=[
        "fifo_init",
        "fifo_size",
        "fifo_push",
        "fifo_head",
        "fifo_pop",
        "fifo_clear",
        "fifo_destroy",
        "fifo_print",
    ],
)
cases(
    "Initialization",
    "Empty operations",
    "Singleton",
    "Ordering and tail",
    "Clear and reuse",
    ("Printed lines", "1\n-2\n3\n"),
    "Mixed sequence",
    "Allocation failure",
)
