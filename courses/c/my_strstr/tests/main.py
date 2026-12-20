from standard import cases, prepare

prepare(
    ["my_strstr.c", "my_strstr.h"],
    prototypes='#include "my_strstr.h"\nint my_strstr(const char *haystack, const char *needle);\n',
)
cases(
    "Empty needle",
    "First occurrence",
    "No match",
    "Overlapping prefixes",
    "Differential samples",
)
