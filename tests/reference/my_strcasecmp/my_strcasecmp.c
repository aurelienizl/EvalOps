#include "my_strcasecmp.h"
static int lower(unsigned char c)
{
    if (c >= 'A' && c <= 'Z')
        return c + 32;
    return c;
}
int my_strcasecmp(const char *s1, const char *s2)
{
    while (*s1 && lower(*s1) == lower(*s2))
    {
        s1++;
        s2++;
    }
    return lower(*s1) - lower(*s2);
}
