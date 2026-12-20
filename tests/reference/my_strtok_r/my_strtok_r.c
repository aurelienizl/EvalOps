#include "my_strtok_r.h"
static int sep(char c, const char *d)
{
    for (; *d; d++)
        if (c == *d)
            return 1;
    return 0;
}
char *my_strtok_r(char *s, const char *d, char **save)
{
    if (!s)
        s = *save;
    while (*s && sep(*s, d))
        s++;
    if (!*s)
    {
        *save = s;
        return NULL;
    }
    char *p = s;
    while (*s && !sep(*s, d))
        s++;
    if (*s)
        *s++ = 0;
    *save = s;
    return p;
}
