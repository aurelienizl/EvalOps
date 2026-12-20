#include "my_itoa_base.h"
char *my_itoa_base(int value, char *s, const char *base)
{
    unsigned len = 0;
    while (base[len])
        len++;
    unsigned x = value;
    if (value < 0)
        x = 0u - x;
    unsigned i = 0;
    do
    {
        s[i++] = base[x % len];
        x /= len;
    } while (x);
    if (value < 0)
        s[i++] = '-';
    s[i] = 0;
    for (unsigned j = 0; j < i / 2; j++)
    {
        char t = s[j];
        s[j] = s[i - 1 - j];
        s[i - 1 - j] = t;
    }
    return s;
}
