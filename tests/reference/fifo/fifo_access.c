#include <stdio.h>
#include <stdlib.h>

#include "fifo.h"
size_t fifo_size(struct fifo *f)
{
    return f->size;
}
int fifo_head(struct fifo *f)
{
    return f->head->data;
}
void fifo_push(struct fifo *f, int e)
{
    struct list *p = calloc(1, sizeof(*p));
    if (!p)
        return;
    p->data = e;
    if (f->tail)
        f->tail->next = p;
    else
        f->head = p;
    f->tail = p;
    f->size++;
}
void fifo_pop(struct fifo *f)
{
    if (!f->head)
        return;
    struct list *p = f->head;
    f->head = p->next;
    free(p);
    f->size--;
    if (!f->head)
        f->tail = NULL;
}
void fifo_print(const struct fifo *f)
{
    for (struct list *p = f->head; p; p = p->next)
        printf("%d\n", p->data);
}
