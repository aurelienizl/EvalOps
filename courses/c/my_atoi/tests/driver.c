#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef MY_ATOI_H
#    define MY_ATOI_H
#    include <stddef.h>

int my_atoi(const char *str);
#endif

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 0)
    {
        assert(my_atoi("+0012") == 12);
        assert(my_atoi("-42") == -42);
        assert(!my_atoi("-0"));
    }
    if (id == 1)
        assert(my_atoi(" \t\n\v\f\r-589") == -589);
    if (id == 2)
    {
        assert(!my_atoi("1 "));
        assert(!my_atoi("-56x"));
        assert(!my_atoi("7+1"));
        assert(!my_atoi("123\n"));
    }
    if (id == 3)
    {
        const char *bad[] = { "",  " ",   "--9", "+-9",  "- 1",
                              "-", "++1", "x10", " +\t7" };
        for (size_t i = 0; i < sizeof bad / sizeof *bad; i++)
            assert(!my_atoi(bad[i]));
    }
    if (id == 4)
    {
        assert(my_atoi("-2147483648") == INT_MIN);
        assert(my_atoi("2147483647") == INT_MAX);
    }
    if (id == 5)
        for (int i = 0; i < 300; i++)
        {
            char b[50];
            int x = rand() - rand();
            sprintf(b, "%d", x);
            assert(my_atoi(b) == x);
        }
    return 0;
}
