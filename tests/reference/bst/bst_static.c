#include "bst_static.h"

#include <stdlib.h>

#include "bst.h"
struct bst *init(size_t n)
{
    struct bst *t = calloc(1, sizeof(*t));
    if (!t)
        return NULL;
    t->data = calloc(n, sizeof(*t->data));
    if (!t->data)
    {
        free(t);
        return NULL;
    }
    t->capacity = n;
    return t;
}
void add(struct bst *t, int x)
{
    size_t i = 0;
    while (i < t->capacity && t->data[i])
        i = 2 * i + 1 + (x >= t->data[i]->val);
    if (i >= t->capacity)
    {
        struct value **p = realloc(t->data, (i + 1) * sizeof(*p));
        if (!p)
            return;
        t->data = p;
        while (t->capacity <= i)
            t->data[t->capacity++] = NULL;
    }
    t->data[i] = malloc(sizeof(**t->data));
    if (t->data[i])
    {
        t->data[i]->val = x;
        t->size++;
    }
}
int search(struct bst *t, int x)
{
    size_t i = 0;
    while (i < t->capacity && t->data[i])
    {
        if (t->data[i]->val == x)
            return i;
        i = i * 2 + 1 + (x > t->data[i]->val);
    }
    return -1;
}
void bst_free(struct bst *t)
{
    if (!t)
        return;
    for (size_t i = 0; i < t->capacity; i++)
        free(t->data[i]);
    free(t->data);
    free(t);
}
