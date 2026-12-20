#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "stack.h"

int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    struct stack *s = NULL;
    if (id == 5)
    {
        s = stack_push(s, 3);
        countdown = 0;
        assert(stack_push(s, 7) == s);
        assert(stack_peek(s) == 3);
        assert(!stack_pop(s));
        return 0;
    }
    if (!id)
        assert(!stack_pop(NULL));
    int a[4096], n = 0;
    for (int i = 0; i < (id == 0 ? 0 : id == 1 ? 1 : id == 4 ? 4000 : 75); i++)
    {
        if (id == 4 && n && rand() % 2)
        {
            s = stack_pop(s);
            n--;
        }
        else
        {
            int v = id == 3 ? -1 : id == 4 ? rand() - rand() : i;
            struct stack *old = s;
            s = stack_push(s, v);
            a[n++] = v;
            assert(s && s->next == old && s->data == v);
        }
        if (n)
            assert(stack_peek(s) == a[n - 1]);
        else
            assert(!s);
    }
    while (n)
    {
        assert(stack_peek(s) == a[--n]);
        s = stack_pop(s);
    }
    assert(!s);

    return 0;
}
