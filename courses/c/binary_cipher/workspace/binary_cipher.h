#ifndef BINARY_CIPHER_H
#define BINARY_CIPHER_H
#include <stddef.h>

void my_xor_crypt(void *data, size_t data_len, const void *key, size_t key_len);
void my_rol_crypt(void *data, size_t data_len, const void *key, size_t key_len);
#endif
