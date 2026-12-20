from standard import cases, prepare

prepare(["my_strcasecmp.c"])
cases(
    "Empty and equal",
    "Prefixes",
    "Case and punctuation",
    "ASCII order",
    "Long common prefix",
)
