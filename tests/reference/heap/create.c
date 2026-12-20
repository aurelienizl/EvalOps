#include <stdlib.h>

#include "heap.h"
struct heap *create_heap(void)
{
    struct heap *h = calloc(1, sizeof(*h));
    if (!h)
        return NULL;
    h->capacity = 8;
    h->array = malloc(8 * sizeof(int));
    if (!h->array)
    {
        free(h);
        return NULL;
    }
    return h;
}
