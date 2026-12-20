#include <stdio.h>

#include "heap.h"
static void show(const struct heap *h, size_t i)
{
    if (i >= h->size)
        return;
    if (i)
        putchar(' ');
    printf("%d", h->array[i]);
    show(h, i * 2 + 1);
    show(h, i * 2 + 2);
}
void print_heap(const struct heap *h)
{
    show(h, 0);
    putchar('\n');
}
