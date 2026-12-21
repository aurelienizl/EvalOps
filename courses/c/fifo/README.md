# FIFO

## File tree

```text
fifo/
    Makefile  (to submit)
    fifo.h
    fifo_access.c  (to submit)
    fifo_setup_destroy.c  (to submit)
```

## Build requirements

**Makefile targets**

- `library` — Produces the libfifo.a library containing all the following functions at the root of the fifo exercise. This must be the first target.
- `clean` — Deletes everything produced by make

**Authorized functions** — `calloc(3)`, `free(3)`, `malloc(3)`, `printf(3)`, `putchar(3)`, `puts(3)`

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

The goal here is to achieve a functional queue.

Fifo (First in first out), also know as queue, is a data structure to organize your data, that act like a waiting list: elements goes out of the structure in the same order that they were inserted.

## 2 Preamble

You must use the file `fifo.h` that is given to you.

### 2.1 Description

Your structure holding the elements must be named list:

```c
struct list
{
    int data;
    struct list *next;
};
```

The queue structure must be named fifo:

```c
struct fifo
{
    struct list *head;
    struct list *tail;
    size_t size;
};
```

- You must use the above structures as is for your grade to be positive.
- The case where the pointer to the queue is `NULL` will not be tested.
- If malloc fails: the function must not behave as expected (e.g. no modification like size increase). If the function should have returned a pointer, `NULL` must be returned instead.
- Note that the type in the fifo structure is `size_t`. This type can be found in the `stddef.h` header file.

## 3 fifo_init

**Filename** — `fifo_setup_destroy.c`

```c
struct fifo *fifo_init(void);
```

Create a new queue and initialize it.

## 4 fifo_size

**Filename** — `fifo_access.c`

```c
size_t fifo_size(struct fifo *fifo);
```

Return the number of elements in the queue.

## 5 fifo_push

**Filename** — `fifo_access.c`

```c
void fifo_push(struct fifo *fifo, int elt);
```

Add a new element to the queue.

> **Tips** As a waiting list, new elements are pushed to the tail.

## 6 fifo_head

**Filename** — `fifo_access.c`

```c
int fifo_head(struct fifo *fifo);
```

Return the head element of the queue (i.e. the next to be removed). The case when the queue is empty will not be tested.

## 7 fifo_pop

**Filename** — `fifo_access.c`

```c
void fifo_pop(struct fifo *fifo);
```

Remove the head of the queue. If the queue is empty, nothing has to be done. Take care to not loose the tail of the queue and to not cause memory leaks.

## 8 fifo_clear

**Filename** — `fifo_setup_destroy.c`

```c
void fifo_clear(struct fifo *fifo);
```

Remove all elements from the queue. Your queue must be usable after the call to clear. Once again, take care of your memory management.

## 9 fifo_destroy

**Filename** — `fifo_setup_destroy.c`

```c
void fifo_destroy(struct fifo *fifo);
```

Empty the queue and free the fifo structure. Free all resources.

## 10 fifo_print

**Filename** — `fifo_access.c`

```c
void fifo_print(const struct fifo *fifo);
```

Display the elements of the list from head to tail. A line feed must delimit each element. A line feed must also be printed after the last element. If the list is empty, nothing must be printed.

```console
42sh$ ./fifo_print | cat -e
1$
-2$
3$
42sh$ ./fifo_print_empty | cat -e
42sh$
```

You must display the queue from head to tail.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.

You may include the standard declaration headers for explicitly authorized functions. Other library calls remain restricted.
