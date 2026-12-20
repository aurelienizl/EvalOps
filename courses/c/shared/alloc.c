/* Fail a selected student allocation without exhausting the sandbox. */
#include <stddef.h>

static int countdown = -1;

static int reject(void)
{
    if (countdown < 0)
        return 0;
    return countdown-- == 0;
}

void *__real_malloc(size_t);
void *__real_calloc(size_t, size_t);
void *__real_realloc(void *, size_t);

void *__wrap_malloc(size_t n)
{
    return reject() ? NULL : __real_malloc(n);
}

void *__wrap_calloc(size_t n, size_t size)
{
    return reject() ? NULL : __real_calloc(n, size);
}

void *__wrap_realloc(void *ptr, size_t size)
{
    return reject() ? NULL : __real_realloc(ptr, size);
}
