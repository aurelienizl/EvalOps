#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "binary_tree.h"
static void properties(struct binary_tree *t, int p, int c, int d, int f, int b)
{
    assert(is_perfect(t) == p);
    assert(is_complete(t) == c);
    assert(is_degenerate(t) == d);
    assert(is_full(t) == f);
    assert(is_bst(t) == b);
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    struct binary_tree a[7] = { { 4, 0, 0 },  { 2, 0, 0 }, { 6, 0, 0 },
                                { -1, 0, 0 }, { 3, 0, 0 }, { 5, 0, 0 },
                                { 7, 0, 0 } };
    for (int i = 0; i < 3; i++)
    {
        a[i].left = &a[2 * i + 1];
        a[i].right = &a[2 * i + 2];
    }
    switch (id)
    {
    case 0:
        assert(size(NULL) == 0 && height(NULL) == -1);
        dfs_print_prefix(NULL);
        dfs_print_infix(NULL);
        dfs_print_postfix(NULL);
        break;
    case 1:
        assert(size(a + 3) == 1 && height(a + 3) == 0);
        properties(a + 3, 1, 1, 1, 1, 1);
        break;
    case 2:
        assert(size(a) == 7 && height(a) == 2);
        properties(a, 1, 1, 0, 1, 1);
        break;
    case 3:
        a[2].right = NULL;
        properties(a, 0, 1, 0, 0, 1);
        break;
    case 4:
        a[1].left = a[1].right = NULL;
        properties(a, 0, 0, 0, 1, 1);
        break;
    case 5:
        a->right = NULL;
        a[1].left = NULL;
        properties(a, 0, 0, 1, 0, 1);
        assert(size(a) == 3 && height(a) == 2);
        break;
    case 6:
        a[4].data = 5;
        assert(!is_bst(a));
        a[4].data = 3;
        a[5].data = 3;
        assert(!is_bst(a));
        break;
    case 7:
        a[3].data = INT_MIN;
        a[6].data = INT_MAX;
        assert(is_bst(a));
        break;
    case 8:
        dfs_print_prefix(a);
        break;
    case 9:
        dfs_print_infix(a);
        break;
    case 10:
        dfs_print_postfix(a);
        break;
    case 11:
        a->left = NULL;
        a[2].left = a[2].right = NULL;
        properties(a, 0, 0, 1, 0, 1);
        break;
    case 12: {
        struct binary_tree t[255] = { 0 };
        for (int i = 0; i < 127; i++)
        {
            t[i].left = t + 2 * i + 1;
            t[i].right = t + 2 * i + 2;
        }
        assert(height(t) == 7 && size(t) == 255 && is_full(t) && is_perfect(t)
               && is_complete(t) && !is_degenerate(t));
        break;
    }
    }

    return 0;
}
