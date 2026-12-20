#include "my_strstr.h"
int my_strstr(const char *h, const char *n)
{
    if (!*n)
        return 0;
    for (int i = 0; h[i]; i++)
    {
        int j = 0;
        while (n[j] && h[i + j] == n[j])
            j++;
        if (!n[j])
            return i;
    }
    return -1;
}
