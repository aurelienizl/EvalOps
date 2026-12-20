#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "levenshtein.h"
static void check(const char *a, const char *b, size_t n)
{
    assert(levenshtein(a, b) == n);
    assert(levenshtein(b, a) == n);
}
static size_t dist(const char *a, const char *b)
{
    if (!*a)
        return strlen(b);
    if (!*b)
        return strlen(a);
    if (*a == *b)
        return dist(a + 1, b + 1);
    size_t x = dist(a + 1, b), y = dist(a, b + 1), z = dist(a + 1, b + 1);
    return 1 + (x < y ? (x < z ? x : z) : (y < z ? y : z));
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 0)
    {
        check("", "", 0);
        check("", "abc", 3);
    }
    if (id == 1)
        check("same", "same", 0);
    if (id == 2)
    {
        check("cab", "cat", 1);
        check("at", "cat", 1);
        check("aa", "aaa", 1);
    }
    if (id == 3)
    {
        check("doom", "tools", 3);
        check("kitten", "sitting", 3);
        check("ab", "ba", 2);
    }
    if (id == 4)
    {
        check("aAa", "AaA", 2);
        check("saturday", "sunday", 3);
    }
    if (id == 5)
        check("a", "abcdefghijklmnop", 15);
    if (id == 6)
        for (int i = 0; i < 60; i++)
        {
            char a[6] = { 0 }, b[6] = { 0 };
            for (int j = 0; j < 5; j++)
            {
                a[j] = 'A' + rand() % 4;
                b[j] = 'A' + rand() % 4;
            }
            check(a, b, dist(a, b));
        }

    return 0;
}
