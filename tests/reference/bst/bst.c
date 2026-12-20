#include "bst.h"

#include <stdlib.h>

#include "bst_static.h"
struct bst_node *create_node(int x)
{
    struct bst_node *t = calloc(1, sizeof(*t));
    if (t)
        t->value = x;
    return t;
}
struct bst_node *add_node(struct bst_node *t, int x)
{
    if (!t)
        return create_node(x);
    if (x < t->value)
        t->left = add_node(t->left, x);
    else
        t->right = add_node(t->right, x);
    return t;
}
const struct bst_node *find(const struct bst_node *t, int x)
{
    while (t && t->value != x)
        t = x < t->value ? t->left : t->right;
    return t;
}
struct bst_node *delete_node(struct bst_node *t, int x)
{
    struct bst_node **p = &t;
    while (*p && (*p)->value != x)
        p = x < (*p)->value ? &(*p)->left : &(*p)->right;
    if (!*p)
        return NULL;
    struct bst_node *old = *p;
    if (old->left && old->right)
    {
        struct bst_node *s = old->left;
        while (s->right)
            s = s->right;
        old->value = s->value;
        old->left = delete_node(old->left, s->value);
    }
    else
    {
        *p = old->left ? old->left : old->right;
        free(old);
    }
    return t;
}
void free_bst(struct bst_node *t)
{
    if (t)
    {
        free_bst(t->left);
        free_bst(t->right);
        free(t);
    }
}
