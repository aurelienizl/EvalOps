#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "my_memcmp.h"
static int sign(int x)
{
    return (x > 0) - (x < 0);
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 0)
        assert(!my_memcmp("a", "b", 0));
    if (id == 1)
        for (int i = 0; i < 256; i++)
            for (int j = 0; j < 256; j++)
            {
                unsigned char x = i, y = j;
                assert(sign(my_memcmp(&x, &y, 1)) == sign(i - j));
            }
    if (id == 2)
    {
        assert(!my_memcmp("a\0b", "a\0c", 2));
        assert(my_memcmp("a\0b", "a\0c", 3) < 0);
    }
    if (id == 3)
        assert(my_memcmp("0zz", "1aa", 3) < 0);
    if (id == 4)
        for (int n = 1; n < 100; n++)
        {
            char *a = malloc(n), *b = malloc(n);
            for (int i = 0; i < n; i++)
                a[i] = b[i] = rand();
            assert(!my_memcmp(a, b, n));
            b[n - 1] ^= 1;
            assert(sign(my_memcmp(a, b, n)) == sign(memcmp(a, b, n)));
            free(a);
            free(b);
        }

    return 0;
}
