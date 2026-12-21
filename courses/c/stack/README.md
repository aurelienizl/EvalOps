# Stack

## File tree

```text
stack/
    stack.c  (to submit)
    stack.h
```

## Build requirements

**Authorized functions** — `malloc(3)`, `calloc(3)`, `free(3)`

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

You have to implement a stack (a LIFO data structure) of integers.

The structure used for this exercise is the following:

```c
struct stack
{
    int data;
    struct stack *next;
};
```

### 1.1 Insertion

```c
struct stack *stack_push(struct stack *s, int e);
```

This function adds the e element on top of the stack s and returns the top of the stack after the insertion. If any error occurs, you have to return s as it was when your function was called.

> **Be careful!** Calling `stack_push`(`NULL`, 42) is not an error, it should return a stack with a single element, 42.

### 1.2 Remove

```c
struct stack *stack_pop(struct stack *s);
```

This function removes the top of the stack s and returns the new top. If s is `NULL`, returns `NULL`.

### 1.3 Get Value

```c
int stack_peek(struct stack *s);
```

This function returns the data stored at the top of the stack. You do not have to handle the case where s is `NULL`.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.

You may include the standard declaration headers for explicitly authorized functions. Other library calls remain restricted.
