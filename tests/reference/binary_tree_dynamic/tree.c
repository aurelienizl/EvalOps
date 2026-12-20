#include <stdio.h>

#include "binary_tree.h"
int size(const struct binary_tree *t)
{
    if (!t)
        return 0;
    return 1 + size(t->left) + size(t->right);
}
int height(const struct binary_tree *t)
{
    if (!t)
        return -1;
    int a = height(t->left);
    int b = height(t->right);
    return 1 + (a > b ? a : b);
}
void dfs_print_prefix(const struct binary_tree *t)
{
    if (t)
    {
        printf("%d ", t->data);
        dfs_print_prefix(t->left);
        dfs_print_prefix(t->right);
    }
}
void dfs_print_infix(const struct binary_tree *t)
{
    if (t)
    {
        dfs_print_infix(t->left);
        printf("%d ", t->data);
        dfs_print_infix(t->right);
    }
}
void dfs_print_postfix(const struct binary_tree *t)
{
    if (t)
    {
        dfs_print_postfix(t->left);
        dfs_print_postfix(t->right);
        printf("%d ", t->data);
    }
}
int is_full(const struct binary_tree *t)
{
    return !t
        || ((!t->left == !t->right) && is_full(t->left) && is_full(t->right));
}
int is_degenerate(const struct binary_tree *t)
{
    return !t
        || ((!t->left || !t->right) && is_degenerate(t->left)
            && is_degenerate(t->right));
}
int is_perfect(const struct binary_tree *t)
{
    return !t
        || (height(t->left) == height(t->right) && is_perfect(t->left)
            && is_perfect(t->right));
}
