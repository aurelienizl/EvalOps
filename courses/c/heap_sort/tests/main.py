from standard import cases, prepare

prepare(
    ["heap_sort.c", "heap_sort.h"],
    prototypes='#include "heap_sort.h"\nvoid heapify(int *array, size_t size);\nvoid heap_sort(int *array, size_t size);\n',
)
cases(
    "Heapify empty and singleton",
    "Heapify descending",
    "Heapify mixed and duplicate keys",
    "Heapify random permutations",
    "Sort empty and singleton",
    "Sort presorted",
    "Sort extremes",
    "Sort random data",
)
