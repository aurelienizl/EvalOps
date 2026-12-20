#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef BST_H
#    define BST_H
#    include <stddef.h>

struct bst_node
{
    int value;
    struct bst_node *left;
    struct bst_node *right;
};
struct bst_node *create_node(int value);
struct bst_node *add_node(struct bst_node *tree, int value);
struct bst_node *delete_node(struct bst_node *tree, int value);
const struct bst_node *find(const struct bst_node *tree, int value);
void free_bst(struct bst_node *tree);
#endif
#ifndef BST_STATIC_H
#    define BST_STATIC_H
#    include <stddef.h>

struct value
{
    int val;
};
struct bst
{
    size_t capacity;
    size_t size;
    struct value **data;
};
struct bst *init(size_t capacity);
void add(struct bst *tree, int value);
int search(struct bst *tree, int value);
void bst_free(struct bst *tree);
#endif

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    int values[] = { 8, 3, 10, 1, 6, 14, 4, 7, 13 };
    if (id == 0)
    {
        assert(!find(NULL, 0));
        assert(!delete_node(NULL, 1));
        free_bst(NULL);
        bst_free(NULL);
    }
    else if (id == 1)
    {
        struct bst_node *p = create_node(-42);
        assert(p && p->value == -42 && !p->left && !p->right);
        free_bst(p);
    }
    else if (id >= 7 && id <= 9)
    {
        struct bst *t = init(1);
        assert(t && t->capacity == 1 && t->size == 0 && t->data && !t->data[0]);
        assert(search(t, 3) == -1);
        int pos[] = { 0, 1, 2, 3, 4, 6, 9, 10, 13 };
        for (int i = 0; i < 9; i++)
        {
            int x = id == 7 ? values[i] : id == 8 ? i : -i;
            int j = id == 7 ? pos[i] : id == 8 ? (2 << i) - 2 : (1 << i) - 1;
            add(t, x);
            assert(t->size == (size_t)i + 1 && t->capacity > (size_t)j);
            assert(t->data[j] && t->data[j]->val == x && search(t, x) == j);
        }
        assert(search(t, 999) == -1);
        assert(search(t, 0) == (id == 7 ? -1 : 0));
        bst_free(t);
    }
    else
    {
        struct bst_node *t = NULL;
        for (int i = 0; i < 9; i++)
            t = add_node(t, values[i]);
        if (id == 2)
        {
            assert(t->value == 8 && t->left->right->value == 6
                   && t->right->right->left->value == 13);
            for (int i = 0; i < 9; i++)
                assert(find(t, values[i])->value == values[i]);
            assert(!find(t, 9));
        }
        if (id == 3)
        {
            t = delete_node(t, 1);
            assert(!t->left->left && !find(t, 1));
        }
        if (id == 4)
        {
            t = delete_node(t, 14);
            assert(t->right->right->value == 13 && !find(t, 14));
        }
        if (id == 5)
        {
            t = delete_node(t, 8);
            assert(t->value == 7 && !find(t, 8) && !t->left->right->right);
            assert(find(t, 4) && find(t, 13));
        }
        if (id == 6)
        {
            assert(!delete_node(t, -100));
            assert(find(t, 10));
        }
        if (id == 10)
        {
            for (int i = 0; i < 9; i++)
            {
                t = delete_node(t, values[i]);
                for (int j = i + 1; j < 9; j++)
                    assert(find(t, values[j]));
            }
            assert(!t);
        }
        if (id == 11)
        {
            t = add_node(t, INT_MIN);
            t = add_node(t, INT_MAX);
            assert(find(t, INT_MIN) && find(t, INT_MAX));
        }
        free_bst(t);
    }

    return 0;
}
