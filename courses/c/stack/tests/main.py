from standard import cases, prepare

prepare(["stack.c"], functions=["malloc", "calloc", "free"])
cases(
    "Empty pop",
    "First push",
    "Last in first out",
    "Duplicate and negative values",
    "Mixed operations",
    "Allocation failure",
)
