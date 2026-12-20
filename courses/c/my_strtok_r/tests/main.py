from standard import cases, prepare

prepare(
    ["my_strtok_r.c", "my_strtok_r.h"],
    prototypes='#include "my_strtok_r.h"\nchar *my_strtok_r(char *str, const char *delim, char **saveptr);\n',
)
cases(
    "Empty inputs",
    "Runs of delimiters",
    "Multiple separators",
    "Independent state",
    "Changing delimiters",
)
