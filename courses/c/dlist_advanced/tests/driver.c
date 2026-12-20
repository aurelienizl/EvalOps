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
static int cmp(const void *x, const void *y)
{
    return *(const int *)x - *(const int *)y;
}

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    int a[] = { 3, 1, 4, 1, 5 };
    int b[] = { 1, 1, 3, 4, 5 };
    struct dlist *l = mk(a, 5);
    struct dlist *r = mk(b, 5);
    switch (id)
    {
    case 0:
        for (int i = -16; i <= 16; i++)
        {
            int t[5];
            for (int j = 0; j < 5; j++)
                t[(j + i + 20) % 5] = a[j];
            dlist_shift(l, i);
            verify(l, t, 5);
            dlist_shift(l, -i);
            verify(l, a, 5);
        }
        break;
    case 1:
        assert(dlist_add_sort(r, -1) == -1 && dlist_add_sort(r, 0) == 1
               && dlist_add_sort(r, 3) == 1 && dlist_add_sort(r, 8) == 1);
        verify(r, (int[]){ 0, 1, 1, 3, 3, 4, 5, 8 }, 8);
        break;
    case 2:
        assert(dlist_remove_eq(l, 1) == 1 && !dlist_remove_eq(l, 9));
        verify(l, (int[]){ 3, 4, 1, 5 }, 4);
        assert(dlist_remove_eq(l, 3) && dlist_remove_eq(l, 5));
        verify(l, (int[]){ 4, 1 }, 2);
        break;
    case 3: {
        struct dlist *c = dlist_copy(l);
        verify(c, a, 5);
        c->head->data = 9;
        c->tail->data = 10;
        drop(c);
        verify(l, a, 5);
        break;
    }
    case 4:
        dlist_sort(l);
        verify(l, b, 5);
        dlist_sort(l);
        verify(l, b, 5);
        break;
    case 5: {
        struct dlist *c = mk((int[]){ 0, 2, 4, 7 }, 4);
        dlist_merge(r, c);
        verify(r, (int[]){ 0, 1, 1, 2, 3, 4, 4, 5, 7 }, 9);
        verify(c, NULL, 0);
        dlist_merge(c, r);
        verify(r, NULL, 0);
        verify(c, (int[]){ 0, 1, 1, 2, 3, 4, 4, 5, 7 }, 9);
        drop(c);
        break;
    }
    case 6:
        for (int n = 0; n < 6; n++)
            for (int m = 0; m < 6; m++)
            {
                struct dlist *x = mk(a, n);
                struct dlist *y = mk(b, m);
                unsigned d[6][6];
                for (int i = 0; i <= n; i++)
                    for (int j = 0; j <= m; j++)
                    {
                        if (!i || !j)
                            d[i][j] = i + j;
                        else
                        {
                            unsigned u = d[i - 1][j] + 1, v = d[i][j - 1] + 1,
                                     w = d[i - 1][j - 1]
                                + (a[i - 1] != b[j - 1]);
                            d[i][j] = u < v ? u : v;
                            if (w < d[i][j])
                                d[i][j] = w;
                        }
                    }
                assert(dlist_levenshtein(x, y) == d[n][m]);
                drop(x);
                drop(y);
            }
        break;
    case 7: {
        struct dlist *x = mk(NULL, 0);
        dlist_shift(x, 1);
        dlist_sort(x);
        assert(!dlist_remove_eq(x, 2));
        struct dlist *y = dlist_copy(x);
        verify(y, NULL, 0);
        drop(y);
        assert(dlist_add_sort(x, 1) == 1);
        dlist_shift(x, -2);
        verify(x, b, 1);
        drop(x);
        break;
    }
    case 8:
        countdown = 0;
        assert(dlist_add_sort(r, 3) == -1);
        verify(r, b, 5);
        countdown = 0;
        assert(!dlist_copy(l));
        countdown = 2;
        assert(!dlist_copy(l));
        verify(l, a, 5);
        break;
    case 9: {
        int t[128];
        for (int i = 0; i < 128; i++)
            t[i] = rand() % 23;
        struct dlist *c = mk(t, 128);
        qsort(t, 128, sizeof(int), cmp);
        dlist_sort(c);
        verify(c, t, 128);
        drop(c);
        break;
    }
    }
    drop(l);
    drop(r);

    return 0;
}
