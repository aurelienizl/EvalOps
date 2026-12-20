from standard import cases, prepare

prepare(
    ["my_strcmp.c", "my_strcmp.h"],
    prototypes='#include "my_strcmp.h"\nint my_strcmp(const char *s1, const char *s2);\n',
)
cases(
    "Empty and equal",
    "Prefixes",
    "Case and punctuation",
    "ASCII order",
    "Long common prefix",
)
