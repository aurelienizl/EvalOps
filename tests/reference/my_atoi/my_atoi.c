#include "my_atoi.h"
int my_atoi(const char *s)
{
    while (*s == ' ' || (*s >= '\t' && *s <= '\r'))
        s++;
    int neg = *s == '-';
    if (neg || *s == '+')
        s++;
    int value = 0;
    for (; *s; s++)
    {
        if (*s < '0' || *s > '9')
            return 0;
        value = value * 10 - (*s - '0');
    }
    return neg ? value : -value;
}
