#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "hash_map.h"

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    if (id == 5)
    {
        countdown = 0;
        assert(!hash_map_init(7));
    }
    size_t n = (id == 4 || id == 0) ? 7 : 1;
    struct hash_map *m = hash_map_init(n);
    assert(m && m->size == n && m->data);
    for (size_t i = 0; i < n; i++)
        assert(!m->data[i]);
    if (id == 0)
    {
        assert(!hash_map_get(m, "a") && !hash_map_remove(m, "a"));
        hash_map_dump(m);
    }
    else if (id == 5)
    {
        bool update = true;
        countdown = 0;
        assert(!hash_map_insert(m, "name", "hi", &update) && update);
        assert(!hash_map_get(m, "name"));
    }
    else if (id == 6)
    {
        char key[100][16];
        for (int i = 0; i < 100; i++)
        {
            sprintf(key[i], "%d", i);
            assert(hash_map_insert(m, key[i], key[i], NULL));
        }
        for (int i = 0; i < 100; i++)
            assert(!strcmp(hash_map_get(m, key[i]), key[i]));
        hash_map_free(m);
        return 0;
    }
    else
    {
        bool updated = true;
        assert(hash_map_insert(m, "SKI", "winter", &updated) && !updated);
        assert(hash_map_insert(m, "ACU", "51", NULL));
        assert(!strcmp(hash_map_get(m, "SKI"), "winter"));
        if (id == 1)
        {
            assert(!strcmp(m->data[0]->key, "ACU"));
            assert(!strcmp(m->data[0]->next->key, "SKI"));
            assert(!hash_map_get(m, "none"));
        }
        if (id == 2)
        {
            char k[] = "SKI";
            assert(hash_map_insert(m, k, "new", &updated) && updated);
            assert(!strcmp(hash_map_get(m, "SKI"), "new"));
            assert(!m->data[0]->next->next);
        }
        if (id == 3)
        {
            assert(hash_map_insert(m, "", "empty", NULL));
            assert(hash_map_remove(m, "ACU"));
            assert(!hash_map_remove(m, "ACU"));
            assert(hash_map_remove(m, ""));
            assert(hash_map_remove(m, "SKI"));
            assert(!m->data[0]);
        }
        if (id == 4)
        {
            hash_map_insert(m, "TARAN", "W", NULL);
            hash_map_insert(m, "C", "42", NULL);
            hash_map_insert(m, "42", "life", NULL);
            hash_map_dump(m);
        }
    }
    hash_map_free(m);
    return 0;
}
