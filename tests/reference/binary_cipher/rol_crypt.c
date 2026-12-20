#include "binary_cipher.h"
void my_rol_crypt(void *data, size_t data_len, const void *key, size_t key_len)
{
    unsigned char *p = data;
    const unsigned char *k = key;
    for (size_t i = 0; i < data_len; i++)
        p[i] += k[i % key_len];
}
