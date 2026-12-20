#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef MY_STRTOK_R_H
#    define MY_STRTOK_R_H
#    include <stddef.h>

char *my_strtok_r(char *str, const char *delim, char **saveptr);
#endif
static void check(const char *src, const char *delim)
{
    char a[80], b[80];
    strcpy(a, src);
    strcpy(b, src);
    char *x = NULL, *y = NULL;
    char *p = my_strtok_r(a, delim, &x), *q = strtok_r(b, delim, &y);
    while (q)
    {
        assert(p == a + (q - b) && !strcmp(p, q));
        p = my_strtok_r(NULL, delim, &x);
        q = strtok_r(NULL, delim, &y);
    }
    assert(!p);
}
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 0)
    {
        check("", ",");
        check("abc", "");
        check(",,,", ",");
    }
    if (id == 1)
        check(",,one,two,,,three,,,", ",");
    if (id == 2)
        check("foo bar,baz;\tend", " ,;\t");
    if (id == 3)
    {
        char a[] = "a,b", b[] = "1:2";
        char *x = NULL, *y = NULL;
        assert(my_strtok_r(a, ",", &x) == a);
        assert(my_strtok_r(b, ":", &y) == b);
        assert(!strcmp(my_strtok_r(NULL, ",", &x), "b"));
        assert(!strcmp(my_strtok_r(NULL, ":", &y), "2"));
    }
    if (id == 4)
    {
        char a[] = "a/b:c,d";
        char *x = NULL;
        assert(!strcmp(my_strtok_r(a, "/", &x), "a"));
        assert(!strcmp(my_strtok_r(NULL, ":", &x), "b"));
        assert(!strcmp(my_strtok_r(NULL, ",", &x), "c"));
        assert(!strcmp(my_strtok_r(NULL, ",", &x), "d"));
        assert(!my_strtok_r(NULL, ",", &x));
    }

    return 0;
}
