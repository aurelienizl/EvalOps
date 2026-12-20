#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "binary_cipher.h"

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    unsigned char key[64], copy[64], buf[1026], expect[1026];
    for (int round = 0; round < 100; round++)
    {
        size_t n = id % 4 == 0 ? 0 : id % 4 == 1 ? 31 : id % 4 == 2 ? 7 : 1024;
        size_t len = id % 4 == 1 ? 3 : id % 4 == 2 ? 64 : 1 + rand() % 64;
        for (size_t i = 0; i < 64; i++)
            key[i] = copy[i] = round ? rand() : 255;
        for (size_t i = 0; i < sizeof buf; i++)
            buf[i] = expect[i] = round ? rand() : (int)i;
        for (size_t i = 0; i < n; i++)
        {
            unsigned x = key[i % len];
            if (id < 4)
                expect[i + 1] ^= x;
            else
                expect[i + 1] += x;
        }
        if (id < 4)
            my_xor_crypt(buf + 1, n, key, len);
        else
            my_rol_crypt(buf + 1, n, key, len);
        assert(!memcmp(key, copy, sizeof key));
        assert(!memcmp(buf, expect, sizeof buf));
    }

    return 0;
}
