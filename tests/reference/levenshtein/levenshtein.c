#include "levenshtein.h"

#include <stdlib.h>
static size_t length(const char *p)
{
    size_t n = 0;
    while (*p++)
        n++;
    return n;
}
static size_t min(size_t a, size_t b)
{
    return a < b ? a : b;
}
size_t levenshtein(const char *a, const char *b)
{
    size_t n = length(b);
    size_t *row = malloc((n + 1) * sizeof(*row));
    if (!row)
        return 0;
    for (size_t i = 0; i <= n; i++)
        row[i] = i;
    for (size_t i = 0; a[i]; i++)
    {
        size_t prev = i;
        row[0] = i + 1;
        for (size_t j = 1; j <= n; j++)
        {
            size_t temp = row[j];
            row[j] =
                min(prev + (a[i] != b[j - 1]), 1 + min(row[j - 1], row[j]));
            prev = temp;
        }
    }
    size_t res = row[n];
    free(row);
    return res;
}
