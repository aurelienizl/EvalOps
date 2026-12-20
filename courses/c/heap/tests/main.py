import evalops as lab
from standard import cases, prepare

prepare(
    ["Makefile", "add.c", "create.c", "del.c", "pop.c", "print.c"],
    functions=["malloc", "calloc", "realloc", "free", "putchar", "assert", "printf"],
    library="heap",
    symbols=["create_heap", "add", "pop", "delete_heap", "print_heap"],
)
cases(
    "Initial state",
    "Ascending keys",
    "Duplicates and negatives",
    "Growth and shrink",
    "Mixed priorities",
    ("Preorder", "8 6 1 3 4\n"),
    ("Singleton output", "-5\n"),
    "Allocation failure",
)
result = lab.run(args=["8", "1"])
lab.check(
    "Empty pop asserts",
    not result.failure
    and not result.stdout
    and result.code == 134
    and "assert" in result.stderr.lower()
    and "Sanitizer" not in result.stderr
    and "runtime error:" not in result.stderr,
)
