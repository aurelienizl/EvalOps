from standard import cases, prepare

prepare(
    ["my_itoa.c", "my_itoa.h"],
    prototypes='#include "my_itoa.h"\nchar *my_itoa(int value, char *s);\n',
)
cases("Zero", "Signed decimal", "Boundaries", "Random values")
