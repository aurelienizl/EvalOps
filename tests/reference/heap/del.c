#include <stdlib.h>

#include "heap.h"
void delete_heap(struct heap *h)
{
    free(h->array);
    free(h);
}
