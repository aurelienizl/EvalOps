#include <stdlib.h>

#include "fifo.h"
struct fifo *fifo_init(void)
{
    return calloc(1, sizeof(struct fifo));
}
void fifo_destroy(struct fifo *f)
{
    fifo_clear(f);
    free(f);
}
void fifo_clear(struct fifo *f)
{
    while (f->head)
        fifo_pop(f);
}
