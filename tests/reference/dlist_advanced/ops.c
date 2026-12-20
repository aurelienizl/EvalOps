#include "dlist.h"
int dlist_find(const struct dlist *l, int x)
{
    int i = 0;
    for (struct dlist_item *p = l->head; p; p = p->next)
    {
        if (p->data == x)
            return i;
        i++;
    }
    return -1;
}
void dlist_clear(struct dlist *l)
{
    while (l->size)
        dlist_remove_at(l, 0);
}
void dlist_map_square(struct dlist *l)
{
    for (struct dlist_item *p = l->head; p; p = p->next)
        p->data *= p->data;
}
void dlist_reverse(struct dlist *l)
{
    struct dlist_item *p = l->head;
    l->head = l->tail;
    l->tail = p;
    while (p)
    {
        struct dlist_item *n = p->next;
        p->next = p->prev;
        p->prev = n;
        p = n;
    }
}
void dlist_concat(struct dlist *l, struct dlist *r)
{
    if (!r->size)
        return;
    if (l->tail)
        l->tail->next = r->head;
    else
        l->head = r->head;
    r->head->prev = l->tail;
    l->tail = r->tail;
    l->size += r->size;
    r->head = NULL;
    r->tail = NULL;
    r->size = 0;
}
