#include "hash_map.h"
size_t hash(const char *key)
{
    size_t h = 45;
    while (*key)
    {
        unsigned char c = *key++;
        h = (h * 29) ^ c;
    }
    return h;
}
