#include <stdlib.h>

#include "dlist.h"
void dlist_shift(struct dlist *l, int offset)
{
    if (!l->size)
        return;
    int n = l->size;
    offset %= n;
    if (offset < 0)
        offset += n;
    l->head->prev = l->tail;
    l->tail->next = l->head;
    while (offset--)
        l->head = l->head->prev;
    l->tail = l->head->prev;
    l->head->prev = NULL;
    l->tail->next = NULL;
}
int dlist_add_sort(struct dlist *l, int x)
{
    size_t i = 0;
    for (struct dlist_item *p = l->head; p && p->data < x; p = p->next)
        i++;
    return dlist_insert_at(l, x, i);
}
int dlist_remove_eq(struct dlist *l, int x)
{
    int i = dlist_find(l, x);
    return i >= 0 && dlist_remove_at(l, i) >= 0;
}
struct dlist *dlist_copy(const struct dlist *l)
{
    struct dlist *r = dlist_init();
    if (!r)
        return NULL;
    for (struct dlist_item *p = l->head; p; p = p->next)
        if (!dlist_push_back(r, p->data))
        {
            dlist_clear(r);
            free(r);
            return NULL;
        }
    return r;
}
void dlist_sort(struct dlist *l)
{
    for (struct dlist_item *p = l->head; p; p = p->next)
        for (struct dlist_item *q = p->next; q; q = q->next)
            if (p->data > q->data)
            {
                int t = p->data;
                p->data = q->data;
                q->data = t;
            }
}
void dlist_merge(struct dlist *l, struct dlist *r)
{
    dlist_concat(l, r);
    dlist_sort(l);
}
static unsigned int minimum(unsigned int a, unsigned int b)
{
    return a < b ? a : b;
}
unsigned int dlist_levenshtein(struct dlist *l, struct dlist *r)
{
    unsigned int *row = calloc(r->size + 1, sizeof(*row));
    if (!row)
        return 0;
    for (size_t i = 0; i <= r->size; i++)
        row[i] = i;
    for (struct dlist_item *p = l->head; p; p = p->next)
    {
        unsigned int last = row[0]++;
        size_t j = 1;
        for (struct dlist_item *q = r->head; q; q = q->next)
        {
            unsigned int old = row[j];
            row[j] = minimum(last + (p->data != q->data),
                             1 + minimum(old, row[j - 1]));
            last = old;
            j++;
        }
    }
    unsigned int result = row[r->size];
    free(row);
    return result;
}
