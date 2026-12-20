#include <stdlib.h>

#include "heap.h"
void add(struct heap *h, int x)
{
    if (h->size == h->capacity)
    {
        int *p = realloc(h->array, h->capacity * 2 * sizeof(int));
        if (!p)
            return;
        h->array = p;
        h->capacity *= 2;
    }
    size_t i = h->size++;
    while (i && h->array[(i - 1) / 2] < x)
    {
        h->array[i] = h->array[(i - 1) / 2];
        i = (i - 1) / 2;
    }
    h->array[i] = x;
}
