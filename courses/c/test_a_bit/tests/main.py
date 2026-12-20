from standard import cases, prepare

prepare(
    ["is_set.c", "is_set.h"],
    prototypes='#include "is_set.h"\nunsigned int is_set(unsigned int value, unsigned char n);\n',
)
cases("Low bit", "High bit", "Isolated bits", "Mixed patterns")
