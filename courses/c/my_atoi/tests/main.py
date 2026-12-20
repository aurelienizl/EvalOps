from standard import cases, prepare

prepare(
    ["my_atoi.c", "my_atoi.h"],
    prototypes='#include "my_atoi.h"\nint my_atoi(const char *str);\n',
)
cases(
    "Signs and zeros",
    "All leading whitespace",
    "Invalid suffix",
    "Invalid prefix",
    "Integer limits",
    "Round trips",
)
