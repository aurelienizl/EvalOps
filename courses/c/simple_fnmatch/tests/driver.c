#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "simple_fnmatch.h"
static void check(const char *a, const char *b)
{
    assert(simple_fnmatch(a, b) == fnmatch(a, b, 0));
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 0)
    {
        check("", "");
        check("", "a");
        check("*", "");
        check("?", "");
    }
    if (id == 1)
    {
        check("a?c", "ac");
        check("a?c", "abc");
        check("a?c", "aabc");
    }
    if (id == 2)
    {
        check("a*b", "ab");
        check("a*b", "axxxb");
        check("**", "abc");
        check("ab*", "xab");
    }
    if (id == 3)
    {
        check("*ab*ac", "ababac");
        check("*a*b?d", "xxaaabcde");
        check("a**?*b", "abb");
    }
    if (id == 4)
    {
        check("\\*", "*");
        check("\\?", "x");
        check("\\?", "?");
        check("a\\\\b", "a\\b");
        check("\\a", "a");
        check("\\", "");
    }
    if (id == 5)
    {
        check("*", ".hidden");
        check("a?b", "a/b");
        check("*/b", "a/b");
    }
    if (id == 6)
        for (int i = 0; i < 1000; i++)
        {
            char a[12] = { 0 }, b[10] = { 0 };
            for (int j = rand() % 11; j > 0; j--)
                a[j - 1] = "ab?*\\"[rand() % 5];
            for (int j = rand() % 9; j > 0; j--)
                b[j - 1] = "ab*?"[rand() % 4];
            check(a, b);
        }

    return 0;
}
