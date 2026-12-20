#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
char *my_strcpy(char *, const char *);
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    char s[4097] = { 0 };
    if (id == 1)
        s[0] = 'A';
    if (id == 2)
        memcpy(s, "hello\0world", 12);
    if (id >= 3)
        for (int i = 0; i < 4096; i++)
            s[i] = 1 + rand() % 255;
    size_t n = strlen(s) + 1;
    char *p = malloc(n + (id != 4));
    memset(p, 65, n + (id != 4));
    char original[4097];
    memcpy(original, s, sizeof s);
    assert(my_strcpy(p, s) == p);
    assert(!memcmp(p, original, n));
    assert(!memcmp(s, original, sizeof s));
    if (id != 4)
        assert(p[n] == 'A');
    free(p);
    return 0;
}
