#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef HEAP_SORT_H
#    define HEAP_SORT_H
#    include <stddef.h>

void heapify(int *array, size_t size);
void heap_sort(int *array, size_t size);
#endif
static int cmp(const void *p, const void *q)
{
    int a = *(const int *)p, b = *(const int *)q;
    return (a > b) - (a < b);
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    for (int i = 0; i < 100; i++)
    {
        size_t n = (id % 4 == 0) ? i % 2 : 1 + rand() % 200;
        int *a = malloc((n ? n : 1) * sizeof(int)),
            *b = malloc((n ? n : 1) * sizeof(int));
        for (size_t j = 0; j < n; j++)
        {
            int x = rand() % 13 - 6;
            if (id % 4 == 1)
                x = id < 4 ? -(int)j : (int)j;
            if (id % 4 == 2 && j < 2)
                x = j ? INT_MIN : INT_MAX;
            if (id % 4 == 3)
                x = rand() - rand();
            a[j] = b[j] = x;
        }
        qsort(b, n, sizeof *b, cmp);
        if (id < 4)
        {
            heapify(a, n);
            for (size_t j = 1; j < n; j++)
                assert(a[(j - 1) / 2] >= a[j]);
            qsort(a, n, sizeof *a, cmp);
        }
        else
            heap_sort(a, n);
        assert(!memcmp(a, b, n * sizeof *a));
        free(a);
        free(b);
    }

    return 0;
}
