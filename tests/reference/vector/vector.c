#include "vector.h"

#include <stdio.h>
#include <stdlib.h>
struct vector *vector_init(size_t n)
{
    struct vector *v = calloc(1, sizeof(*v));
    if (!v)
        return NULL;
    v->data = malloc(n * sizeof(int));
    if (!v->data)
    {
        free(v);
        return NULL;
    }
    v->capacity = n;
    return v;
}
void vector_destroy(struct vector *v)
{
    free(v->data);
    free(v);
}
struct vector *vector_resize(struct vector *v, size_t n)
{
    if (n == v->capacity)
        return v;
    int *p = realloc(v->data, n * sizeof(int));
    if (!p)
        return NULL;
    v->capacity = n;
    v->data = p;
    if (n < v->size)
        v->size = n;
    return v;
}
struct vector *vector_insert(struct vector *v, size_t i, int x)
{
    if (i > v->size)
        return NULL;
    if (v->size == v->capacity && !vector_resize(v, 2 * v->capacity))
        return NULL;
    for (size_t j = v->size; j > i; j--)
        v->data[j] = v->data[j - 1];
    v->data[i] = x;
    v->size++;
    return v;
}
struct vector *vector_append(struct vector *v, int elt)
{
    return vector_insert(v, v->size, elt);
}
struct vector *vector_reset(struct vector *v, size_t n)
{
    if (!vector_resize(v, n))
        return NULL;
    v->size = 0;
    return v;
}
struct vector *vector_remove(struct vector *v, size_t i)
{
    if (i >= v->size)
        return NULL;
    if (v->capacity > 1 && v->size - 1 < v->capacity / 2)
    {
        size_t n = v->capacity / 2;
        int *a = malloc(n * sizeof(int));
        if (!a)
            return NULL;
        for (size_t j = 0; j < v->size - 1; j++)
            a[j] = v->data[j + (j >= i)];
        free(v->data);
        v->data = a;
        v->capacity = n;
    }
    else
        for (size_t j = i + 1; j < v->size; j++)
            v->data[j - 1] = v->data[j];
    v->size--;
    return v;
}
void vector_print(const struct vector *v)
{
    if (v)
        for (size_t i = 0; i < v->size; i++)
        {
            if (i)
                putchar(',');
            printf("%d", v->data[i]);
        }
    putchar('\n');
}
