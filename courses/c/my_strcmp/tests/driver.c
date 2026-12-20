#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef MY_STRCMP_H
#    define MY_STRCMP_H
#    include <stddef.h>

int my_strcmp(const char *s1, const char *s2);
#endif
static int sign(int x)
{
    return (x > 0) - (x < 0);
}
static void check(const char *a, const char *b)
{
    assert(sign(my_strcmp(a, b)) == sign(strcmp(a, b)));
    assert(sign(my_strcmp(b, a)) == sign(strcmp(b, a)));
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    char a[1025] = { 0 }, b[1025] = { 0 };
    if (id == 0)
    {
        check("", "");
        check("same", "same");
        check("A\0c", "A\0z");
    }
    if (id == 1)
    {
        check("", "a");
        check("abc", "abcd");
    }
    if (id == 2)
    {
        check("Z", "a");
        check("AzBy", "azbY");
        check("B!", "b?");
        check("[", "{");
    }
    if (id == 3)
        for (int i = 1; i < 128; i++)
            for (int j = 1; j < 128; j++)
            {
                a[0] = i;
                b[0] = j;
                check(a, b);
            }
    if (id == 4)
    {
        for (int i = 0; i < 1023; i++)
            a[i] = b[i] = 1 + rand() % 127;
        a[1023] = 'X';
        b[1023] = 'Y';
        check(a, b);
    }

    return 0;
}
