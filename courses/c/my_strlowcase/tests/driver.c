#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#ifndef MY_STRLOWCASE_H
#    define MY_STRLOWCASE_H
#    include <stddef.h>

void my_strlowcase(char *str);
#endif

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    char *samples[] = { "", "@AZ[az", "Zz019 # _~Y.", "A\0B" };
    char s[4099] = { 0 }, copy[4099] = { 0 };
    if (id == 4)
        for (int i = 0; i < 4096; i++)
            s[i] = 1 + rand() % 127;
    else if (id == 3)
        memcpy(s, samples[3], 4);
    else
        strcpy(s, samples[id]);
    memcpy(copy, s, sizeof s);
    for (int i = 0; copy[i]; i++)
        copy[i] = tolower(copy[i]);
    my_strlowcase(s);
    assert(!memcmp(s, copy, sizeof s));
    my_strlowcase(s);
    assert(!memcmp(s, copy, sizeof s));
    return 0;
}
