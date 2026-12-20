#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "vector.h"
static void verify(struct vector *v, int *a, size_t n, size_t cap)
{
    assert(v && v->size == n && v->capacity == cap && v->data
           && !memcmp(a, v->data, n * sizeof(int)));
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 11)
    {
        countdown = 0;
        assert(!vector_init(2));
    }
    struct vector *v = vector_init(2);
    assert(v && v->size == 0 && v->capacity == 2 && v->data);
    if (id == 8)
    {
        vector_print(NULL);
        vector_print(v);
    }
    int a[1024] = { 1, -2, 3, 4 };
    if (id != 0 && id != 8 && id != 10)
    {
        for (int i = 0; i < 4; i++)
        {
            v = vector_append(v, a[i]);
            verify(v, a, i + 1, i < 2 ? 2 : 4);
        }
        if (id == 2)
        {
            v = vector_resize(v, 4);
            verify(v, a, 4, 4);
            v = vector_resize(v, 19);
            verify(v, a, 4, 19);
        }
        if (id == 3)
        {
            v = vector_resize(v, 2);
            verify(v, a, 2, 2);
        }
        if (id == 4)
        {
            v = vector_insert(v, 0, 9);
            v = vector_insert(v, 2, 8);
            v = vector_insert(v, 6, 7);
            int b[] = { 9, 1, 8, -2, 3, 4, 7 };
            verify(v, b, 7, 8);
        }
        if (id == 5)
        {
            assert(!vector_insert(v, 5, 0) && !vector_remove(v, 4)
                   && !vector_remove(v, (size_t)-1));
            verify(v, a, 4, 4);
        }
        if (id == 6)
        {
            v = vector_remove(v, 1);
            v = vector_remove(v, 2);
            int b[] = { 1, 3 };
            verify(v, b, 2, 4);
            v = vector_remove(v, 0);
            verify(v, b + 1, 1, 2);
        }
        if (id == 7)
        {
            v = vector_reset(v, 10);
            verify(v, a, 0, 10);
            v = vector_append(v, 1);
            verify(v, a, 1, 10);
        }
        if (id == 9)
            vector_print(v);
        if (id == 11)
        {
            countdown = 0;
            assert(!vector_append(v, 5));
            verify(v, a, 4, 4);
            countdown = 0;
            assert(!vector_resize(v, 9));
            verify(v, a, 4, 4);
        }
    }
    if (id == 10)
    {
        size_t n = 0, c = 2;
        for (int i = 0; i < 800; i++)
        {
            if (n > 1 && rand() % 3 == 0)
            {
                size_t j = rand() % n;
                v = vector_remove(v, j);
                n--;
                memmove(a + j, a + j + 1, (n - j) * sizeof(int));
                if (n < c / 2)
                    c /= 2;
            }
            else
            {
                size_t j = rand() % (n + 1);
                int x = rand() - rand();
                memmove(a + j + 1, a + j, (n - j) * sizeof(int));
                a[j] = x;
                v = vector_insert(v, j, x);
                if (n++ == c)
                    c *= 2;
            }
            verify(v, a, n, c);
        }
    }
    vector_destroy(v);

    return 0;
}
