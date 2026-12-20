from standard import cases, prepare

prepare(
    ["Makefile"],
    functions=["calloc", "free", "malloc", "printf", "putchar", "puts"],
    library="dlist",
    flexible=True,
    symbols=[
        "dlist_shift",
        "dlist_add_sort",
        "dlist_remove_eq",
        "dlist_copy",
        "dlist_sort",
        "dlist_merge",
        "dlist_levenshtein",
    ],
)
cases(
    "Rotation",
    "Sorted insertion",
    "First occurrence",
    "Independent copy",
    "Sorting",
    "Merge",
    "Edit distance",
    "Empty inputs",
    "Allocation failure",
    "Random ordering",
)
