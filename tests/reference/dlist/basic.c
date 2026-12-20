#include <stdio.h>
#include <stdlib.h>

#include "dlist.h"
struct dlist *dlist_init(void)
{
    return calloc(1, sizeof(struct dlist));
}
size_t dlist_size(const struct dlist *l)
{
    return l->size;
}
void dlist_print(const struct dlist *l)
{
    for (struct dlist_item *p = l->head; p; p = p->next)
        printf("%d\n", p->data);
}
static struct dlist_item *at(const struct dlist *l, size_t i)
{
    if (i >= l->size)
        return NULL;
    if (i < l->size / 2)
    {
        struct dlist_item *p = l->head;
        while (i--)
            p = p->next;
        return p;
    }
    struct dlist_item *p = l->tail;
    while (++i < l->size)
        p = p->prev;
    return p;
}
int dlist_get(const struct dlist *l, size_t i)
{
    struct dlist_item *p = at(l, i);
    return p ? p->data : -1;
}
int dlist_insert_at(struct dlist *l, int x, size_t i)
{
    if (x < 0 || i > l->size)
        return -1;
    struct dlist_item *n = malloc(sizeof(*n));
    if (!n)
        return -1;
    n->data = x;
    n->next = at(l, i);
    n->prev = n->next ? n->next->prev : l->tail;
    if (n->prev)
        n->prev->next = n;
    else
        l->head = n;
    if (n->next)
        n->next->prev = n;
    else
        l->tail = n;
    l->size++;
    return 1;
}
int dlist_push_front(struct dlist *l, int x)
{
    return dlist_insert_at(l, x, 0) == 1;
}
int dlist_push_back(struct dlist *l, int x)
{
    return dlist_insert_at(l, x, l->size) == 1;
}
int dlist_remove_at(struct dlist *l, size_t i)
{
    struct dlist_item *n = at(l, i);
    if (!n)
        return -1;
    int v = n->data;
    if (n->prev)
        n->prev->next = n->next;
    else
        l->head = n->next;
    if (n->next)
        n->next->prev = n->prev;
    else
        l->tail = n->prev;
    l->size--;
    free(n);
    return v;
}
struct dlist *dlist_split_at(struct dlist *l, size_t i)
{
    if (i > l->size)
        return NULL;
    struct dlist *r = dlist_init();
    if (!r || i == l->size)
        return r;
    r->head = at(l, i);
    r->tail = l->tail;
    r->size = l->size - i;
    l->size = i;
    l->tail = r->head->prev;
    r->head->prev = NULL;
    if (l->tail)
        l->tail->next = NULL;
    else
        l->head = NULL;
    return r;
}
