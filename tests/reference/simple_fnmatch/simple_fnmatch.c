#include "simple_fnmatch.h"
int simple_fnmatch(const char *p, const char *s)
{
    if (!*p)
        return *s != 0;
    if (*p == '*')
    {
        while (*p == '*')
            p++;
        if (!*p)
            return 0;
        while (*s)
        {
            if (!simple_fnmatch(p, s))
                return 0;
            s++;
        }
        return simple_fnmatch(p, s);
    }
    if (!*s)
        return 1;
    if (*p == '?')
        return simple_fnmatch(p + 1, s + 1);
    if (*p == '\\')
        p++;
    if (*p != *s)
        return 1;
    return simple_fnmatch(p + 1, s + 1);
}
