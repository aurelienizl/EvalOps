#include "stack.h"

#include <stdlib.h>
struct stack *stack_push(struct stack *s, int e)
{
    struct stack *p = malloc(sizeof(*p));
    if (!p)
        return s;
    p->data = e;
    p->next = s;
    return p;
}
struct stack *stack_pop(struct stack *s)
{
    if (!s)
        return NULL;
    struct stack *p = s->next;
    free(s);
    return p;
}
int stack_peek(struct stack *s)
{
    return s->data;
}
