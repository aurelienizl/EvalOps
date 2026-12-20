#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "fifo.h"
static void verify(struct fifo *q, const int *a, size_t n)
{
    assert(q && q->size == n && fifo_size(q) == n);
    if (n)
        assert(fifo_head(q) == a[0]);
    struct list *p = q->head, *last = NULL;
    for (size_t i = 0; i < n; i++)
    {
        assert(p && p->data == a[i]);
        last = p;
        p = p->next;
    }
    assert(!p && q->tail == last);
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 7)
    {
        countdown = 0;
        assert(!fifo_init());
    }
    struct fifo *q = fifo_init();
    verify(q, NULL, 0);
    if (id == 1)
    {
        fifo_pop(q);
        fifo_print(q);
        fifo_clear(q);
        verify(q, NULL, 0);
    }
    if (id == 2)
    {
        int a[] = { 9 };
        fifo_push(q, 9);
        verify(q, a, 1);
        fifo_pop(q);
        verify(q, NULL, 0);
    }
    if (id == 3 || id == 4 || id == 5 || id == 7)
    {
        int a[] = { 1, -2, 3 };
        for (int i = 0; i < 3; i++)
            fifo_push(q, a[i]);
        verify(q, a, 3);
        if (id == 3)
        {
            fifo_pop(q);
            verify(q, a + 1, 2);
        }
        if (id == 4)
        {
            fifo_clear(q);
            verify(q, NULL, 0);
            fifo_push(q, 1);
            verify(q, a, 1);
        }
        if (id == 5)
            fifo_print(q);
        if (id == 7)
        {
            countdown = 0;
            fifo_push(q, 19);
            verify(q, a, 3);
        }
    }
    if (id == 6)
    {
        int a[1000];
        size_t h = 0, t = 0;
        for (int i = 0; i < 1000; i++)
        {
            if (h < t && rand() % 2)
            {
                fifo_pop(q);
                h++;
            }
            else
            {
                a[t] = rand() - rand();
                fifo_push(q, a[t++]);
            }
            verify(q, a + h, t - h);
        }
    }
    fifo_destroy(q);
    return 0;
}
