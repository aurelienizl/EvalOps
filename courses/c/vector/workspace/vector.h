#ifndef VECTOR_H
#define VECTOR_H
#include <stddef.h>

struct vector
{
    size_t size; // Number of elements in the vector
    size_t capacity; // Maximum number of elements in the vector
    int *data; // The elements themselves
};
struct vector *vector_init(size_t n);
void vector_destroy(struct vector *v);
struct vector *vector_resize(struct vector *v, size_t n);
struct vector *vector_append(struct vector *v, int elt);
void vector_print(const struct vector *v);
struct vector *vector_reset(struct vector *v, size_t n);
struct vector *vector_insert(struct vector *v, size_t i, int elt);
struct vector *vector_remove(struct vector *v, size_t i);
#endif
