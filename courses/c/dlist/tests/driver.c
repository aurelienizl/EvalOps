#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "dlist.h"
static struct dlist *mk(int *a, size_t n)
{
    struct dlist *l = calloc(1, sizeof(*l));
    for (size_t i = 0; i < n; i++)
    {
        struct dlist_item *p = calloc(1, sizeof(*p));
        p->data = a[i];
        p->prev = l->tail;
        if (l->tail)
            l->tail->next = p;
        else
            l->head = p;
        l->tail = p;
        l->size++;
    }
    return l;
}
static void drop(struct dlist *l)
{
    while (l->head)
    {
        struct dlist_item *p = l->head;
        l->head = p->next;
        free(p);
    }
    free(l);
}
static void verify(struct dlist *l, int *a, size_t n)
{
    assert(l && l->size == n);
    struct dlist_item *prev = NULL;
    struct dlist_item *p = l->head;
    for (size_t i = 0; i < n; i++)
    {
        assert(p && p->prev == prev && p->data == a[i]);
        prev = p;
        p = p->next;
    }
    assert(!p && prev == l->tail);
}

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    int a[256] = { 3, 1, 4, 1, 5 };
    struct dlist *l = mk(a, 5);
    switch (id)
    {
    case 0: {
        struct dlist *r = dlist_init();
        verify(r, NULL, 0);
        assert(!dlist_size(r));
        drop(r);
        countdown = 0;
        assert(!dlist_init());
        break;
    }
    case 1:
        assert(dlist_push_front(l, 0) == 1 && dlist_push_back(l, INT_MAX) == 1);
        verify(l, (int[]){ 0, 3, 1, 4, 1, 5, INT_MAX }, 7);
        break;
    case 2:
        assert(!dlist_push_front(l, -1) && !dlist_push_back(l, INT_MIN)
               && dlist_insert_at(l, -3, 2) == -1
               && dlist_insert_at(l, 6, 6) == -1 && dlist_remove_at(l, 5) == -1
               && !dlist_split_at(l, 6));
        verify(l, a, 5);
        break;
    case 3:
        dlist_print(l);
        dlist_clear(l);
        dlist_print(l);
        break;
    case 4:
        assert(dlist_size(l) == 5 && dlist_find(l, 1) == 1
               && dlist_find(l, 9) == -1 && dlist_find(l, 5) == 4
               && dlist_get(l, 5) == -1);
        for (int i = 0; i < 5; i++)
            assert(dlist_get(l, i) == a[i]);
        break;
    case 5:
        assert(dlist_insert_at(l, 8, 2) == 1 && dlist_insert_at(l, 0, 0) == 1
               && dlist_insert_at(l, 7, 7) == 1);
        verify(l, (int[]){ 0, 3, 1, 8, 4, 1, 5, 7 }, 8);
        break;
    case 6:
        assert(dlist_remove_at(l, 2) == 4 && dlist_remove_at(l, 3) == 5
               && dlist_remove_at(l, 0) == 3);
        verify(l, (int[]){ 1, 1 }, 2);
        break;
    case 7:
        dlist_clear(l);
        verify(l, NULL, 0);
        dlist_clear(l);
        assert(dlist_push_back(l, 3));
        verify(l, a, 1);
        break;
    case 8:
        dlist_map_square(l);
        verify(l, (int[]){ 9, 1, 16, 1, 25 }, 5);
        break;
    case 9:
        dlist_reverse(l);
        verify(l, (int[]){ 5, 1, 4, 1, 3 }, 5);
        dlist_reverse(l);
        verify(l, a, 5);
        dlist_clear(l);
        dlist_reverse(l);
        verify(l, NULL, 0);
        break;
    case 10:
        for (int n = 0; n <= 5; n++)
            for (int i = 0; i <= n; i++)
            {
                struct dlist *x = mk(a, n);
                struct dlist *y = dlist_split_at(x, i);
                verify(x, a, i);
                verify(y, a + i, n - i);
                drop(x);
                drop(y);
            }
        break;
    case 11:
        for (int i = 0; i <= 5; i++)
        {
            struct dlist *x = mk(a, i);
            struct dlist *y = mk(a + i, 5 - i);
            dlist_concat(x, y);
            verify(x, a, 5);
            verify(y, NULL, 0);
            drop(x);
            drop(y);
        }
        break;
    case 12:
        countdown = 0;
        assert(!dlist_push_back(l, 2));
        countdown = 0;
        assert(!dlist_push_front(l, 3));
        countdown = 0;
        assert(dlist_insert_at(l, 3, 2) == -1);
        countdown = 0;
        assert(!dlist_split_at(l, 2));
        verify(l, a, 5);
        break;
    case 13: {
        int n = 5;
        for (int k = 0; k < 200; k++)
        {
            int i = rand() % (n + 1);
            if (i == n || rand() % 2)
            {
                int v = rand();
                assert(dlist_insert_at(l, v, i) == 1);
                memmove(a + i + 1, a + i, (n - i) * sizeof(int));
                a[i] = v;
                n++;
            }
            else
            {
                assert(dlist_remove_at(l, i) == a[i]);
                n--;
                memmove(a + i, a + i + 1, (n - i) * sizeof(int));
            }
            verify(l, a, n);
            assert(dlist_size(l) == (size_t)n);
        }
        break;
    }
    }
    drop(l);

    return 0;
}
