#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
unsigned char rol(unsigned char, unsigned char);
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    for (unsigned v = 0; v < 256; v++)
    {
        unsigned expected = v;
        for (int n = 0; n < 256; n++)
        {
            if ((id == 0 && n == 0) || (id == 1 && n == 1)
                || (id == 2 && n % 8 == 0) || id == 3)
                assert(rol(v, n) == expected);
            expected = (expected * 2) % 256 + expected / 128;
        }
    }
    return 0;
}
