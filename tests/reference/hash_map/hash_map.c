#include "hash_map.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
struct hash_map *hash_map_init(size_t n)
{
    struct hash_map *m = malloc(sizeof(*m));
    if (!m)
        return NULL;
    m->size = n;
    m->data = calloc(n, sizeof(*m->data));
    if (!m->data)
    {
        free(m);
        return NULL;
    }
    return m;
}
bool hash_map_insert(struct hash_map *m, const char *k, char *v, bool *updated)
{
    size_t i = hash(k) % m->size;
    for (struct pair_list *p = m->data[i]; p; p = p->next)
        if (!strcmp(k, p->key))
        {
            p->value = v;
            if (updated)
                *updated = true;
            return true;
        }
    struct pair_list *p = malloc(sizeof(*p));
    if (!p)
        return false;
    p->key = k;
    p->value = v;
    p->next = m->data[i];
    m->data[i] = p;
    if (updated)
        *updated = false;
    return true;
}
const char *hash_map_get(const struct hash_map *m, const char *k)
{
    for (struct pair_list *p = m->data[hash(k) % m->size]; p; p = p->next)
        if (!strcmp(k, p->key))
            return p->value;
    return NULL;
}
bool hash_map_remove(struct hash_map *m, const char *k)
{
    struct pair_list **p = m->data + hash(k) % m->size;
    while (*p)
    {
        if (!strcmp((*p)->key, k))
        {
            struct pair_list *t = *p;
            *p = t->next;
            free(t);
            return true;
        }
        p = &(*p)->next;
    }
    return false;
}
void hash_map_dump(struct hash_map *m)
{
    for (size_t i = 0; i < m->size; i++)
    {
        for (struct pair_list *p = m->data[i]; p; p = p->next)
        {
            printf("%s: %s", p->key, p->value);
            if (p->next)
                printf(", ");
            else
                putchar('\n');
        }
    }
}
void hash_map_free(struct hash_map *m)
{
    for (size_t i = 0; i < m->size; i++)
        while (m->data[i])
            hash_map_remove(m, m->data[i]->key);
    free(m->data);
    free(m);
}
