from standard import cases, prepare

prepare(
    ["Makefile"],
    functions=["printf"],
    headers=["limits.h"],
    library="binary_tree",
    flexible=True,
    symbols=[
        "size",
        "height",
        "dfs_print_prefix",
        "dfs_print_infix",
        "dfs_print_postfix",
        "is_perfect",
        "is_complete",
        "is_degenerate",
        "is_full",
        "is_bst",
    ],
)
cases(
    "Empty tree",
    "Leaf",
    "Perfect tree",
    "Complete last level",
    "Sparse full tree",
    "Alternating chain",
    "Ancestor ordering",
    "Extreme keys",
    ("Prefix", "4 2 -1 3 6 5 7 "),
    ("Infix", "-1 2 3 4 5 6 7 "),
    ("Postfix", "-1 3 2 5 7 6 4 "),
    "Right child only",
    "Large balanced tree",
)
