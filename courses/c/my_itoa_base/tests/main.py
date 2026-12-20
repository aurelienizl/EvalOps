from standard import cases, prepare

prepare(
    ["my_itoa_base.c", "my_itoa_base.h"],
    prototypes='#include "my_itoa_base.h"\nchar *my_itoa_base(int n, char *s, const char *base);\n',
)
cases(
    "Zero",
    "Signed decimal",
    "Boundaries",
    "Random values",
    "Binary and hex",
    "Custom alphabets",
)
