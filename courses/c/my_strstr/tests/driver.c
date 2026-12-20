#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef MY_STRSTR_H
#    define MY_STRSTR_H
#    include <stddef.h>

int my_strstr(const char *haystack, const char *needle);
#endif
static void check(const char *a, const char *b)
{
    const char *p = strstr(a, b);
    assert(my_strstr(a, b) == (p ? p - a : -1));
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 0)
    {
        check("", "");
        check("abc", "");
    }
    if (id == 1)
    {
        check("abcabc", "abc");
        check("abca", "ca");
        check("xaxax", "a");
    }
    if (id == 2)
    {
        check("abc", "abcde");
        check("aBc", "b");
    }
    if (id == 3)
    {
        check("aaaaab", "aaab");
        check("abababac", "ababac");
    }
    if (id == 4)
        for (int k = 0; k < 500; k++)
        {
            char a[40], b[8];
            for (int i = 0; i < 39; i++)
                a[i] = 'a' + rand() % 3;
            a[39] = 0;
            for (int i = 0; i < 7; i++)
                b[i] = 'a' + rand() % 3;
            b[7] = 0;
            check(a, b);
        }
    return 0;
}
