#include "my_memcmp.h"
int my_memcmp(const void *s1, const void *s2, size_t num)
{
    const unsigned char *a = s1;
    const unsigned char *b = s2;
    for (size_t i = 0; i < num; i++)
        if (a[i] != b[i])
            return a[i] - b[i];
    return 0;
}
