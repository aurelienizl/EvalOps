from standard import cases, prepare

prepare(["levenshtein.c"], functions=["malloc", "free"])
cases(
    "Empty",
    "Identity",
    "Single edits",
    "Combined edits",
    "Symmetry",
    "Unequal lengths",
    "Random short strings",
)
