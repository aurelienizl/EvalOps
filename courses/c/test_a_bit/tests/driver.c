#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef IS_SET_H
#    define IS_SET_H
#    include <stddef.h>

unsigned int is_set(unsigned int value, unsigned char n);
#endif

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    for (unsigned n = 1; n <= 32; n++)
    {
        if (id == 0 && n != 1)
            continue;
        if (id == 1 && n != 32)
            continue;
        unsigned mask = 1u << (n - 1);
        assert(is_set(0, n) == 0 && is_set(UINT_MAX, n) == 1);
        assert(is_set(mask, n) == 1 && is_set(~mask, n) == 0);
        if (id == 3)
            for (int j = 0; j < 300; j++)
            {
                unsigned v = (unsigned)rand() ^ ((unsigned)rand() << 16);
                assert(is_set(v, n) == !!(v & mask));
            }
    }
    return 0;
}
