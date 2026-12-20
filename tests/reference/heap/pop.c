#include <assert.h>
#include <stdlib.h>

#include "heap.h"
int pop(struct heap *h)
{
    assert(h->size);
    int val = h->array[0];
    int last = h->array[--h->size];
    size_t i = 0;
    while (i < h->size / 2)
    {
        size_t j = i * 2 + 1;
        if (j + 1 < h->size && h->array[j + 1] > h->array[j])
            j++;
        if (h->array[j] <= last)
            break;
        h->array[i] = h->array[j];
        i = j;
    }
    h->array[i] = last;
    if (h->capacity > 8 && h->size < h->capacity / 2)
    {
        int *p = realloc(h->array, h->capacity / 2 * sizeof(int));
        if (p)
        {
            h->array = p;
            h->capacity /= 2;
        }
    }
    return val;
}
