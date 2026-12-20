#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "heap.h"
static int cmp(const void *p, const void *q)
{
    int a = *(const int *)p, b = *(const int *)q;
    return (a > b) - (a < b);
}
static void verify(struct heap *h, size_t n, size_t cap)
{
    assert(h->size == n && h->capacity == cap);
    for (size_t i = 1; i < n; i++)
        assert(h->array[i] <= h->array[(i - 1) / 2]);
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 7)
    {
        countdown = 0;
        assert(!create_heap());
    }
    struct heap *h = create_heap();
    assert(h && h->capacity == 8 && h->size == 0 && h->array);
    if (id == 8)
    {
        pop(h);
        abort();
    }
    if (id == 5)
    {
        int a[] = { 8, 6, 4, 1, 3 };
        for (int i = 0; i < 5; i++)
            add(h, a[i]);
        print_heap(h);
    }
    else if (id == 6)
    {
        add(h, -5);
        print_heap(h);
    }
    else if (id >= 1 && id <= 4)
    {
        int a[512];
        size_t n = 0, cap = 8;
        for (int i = 0; i < 500; i++)
        {
            int x = id == 1 ? i : id == 2 ? -i % 7 : rand() - rand();
            a[n] = x;
            add(h, x);
            if (n++ == cap)
                cap *= 2;
            verify(h, n, cap);
        }
        qsort(a, n, sizeof(int), cmp);
        while (n)
        {
            assert(pop(h) == a[--n]);
            if (n < cap / 2 && cap > 8)
                cap /= 2;
            verify(h, n, cap);
        }
    }
    delete_heap(h);
    return 0;
}
