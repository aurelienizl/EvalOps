#include "binary_tree.h"
static int complete(const struct binary_tree *t, int i, int n)
{
    return !t
        || (i < n && complete(t->left, 2 * i + 1, n)
            && complete(t->right, 2 * i + 2, n));
}
int is_complete(const struct binary_tree *t)
{
    return complete(t, 0, size(t));
}
static int ordered(const struct binary_tree *t, const int *min, const int *max)
{
    return !t
        || ((!min || t->data > *min) && (!max || t->data < *max)
            && ordered(t->left, min, &t->data)
            && ordered(t->right, &t->data, max));
}
int is_bst(const struct binary_tree *t)
{
    return ordered(t, NULL, NULL);
}
