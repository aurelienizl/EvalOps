#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef MY_ITOA_BASE_H
#    define MY_ITOA_BASE_H
#    include <stddef.h>

char *my_itoa_base(int n, char *s, const char *base);
#endif
static void check(int n, const char *base)
{
    char digits[64];
    char *p = digits + 63;
    *p = 0;
    long long x = n;
    if (x < 0)
        x = -x;
    size_t len = strlen(base);
    do
    {
        *--p = base[x % len];
        x /= len;
    } while (x);
    if (n < 0)
        *--p = '-';
    size_t cap = strlen(p) + 1;
    char *dst = malloc(cap);
    memset(dst, 127, cap);
    assert(my_itoa_base(n, dst, base) == dst);
    assert(!memcmp(dst, p, cap));
    free(dst);
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 0)
        check(0, "0123456789");
    if (id == 1)
    {
        check(1, "0123456789");
        check(-10, "0123456789");
        check(-12345, "0123456789");
    }
    if (id == 2)
    {
        check(INT_MAX, "0123456789");
        check(-INT_MAX, "0123456789");
    }
    if (id == 3)
        for (int i = 0; i < 200; i++)
            check(rand() - rand(), "0123456789");
    if (id == 4)
    {
        check(0, "01");
        check(42, "0123456789ABCDEF");
        check(INT_MAX, "01");
    }
    if (id == 5)
    {
        check(80, "0123456");
        check(-573, "abcdefghij");
        check(INT_MIN, "0123456789");
        for (int i = 0; i < 100; i++)
        {
            check(rand(), "xZ!");
            check(rand(), "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghi");
        }
    }

    return 0;
}
