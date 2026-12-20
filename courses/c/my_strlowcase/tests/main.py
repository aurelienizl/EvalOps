from standard import cases, prepare

prepare(
    ["my_strlowcase.c", "my_strlowcase.h"],
    prototypes='#include "my_strlowcase.h"\nvoid my_strlowcase(char *str);\n',
)
cases(
    "Empty",
    "ASCII boundaries",
    "Mixed punctuation",
    "Embedded terminator",
    "Long input",
)
