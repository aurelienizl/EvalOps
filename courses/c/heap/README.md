# Heap

## File tree

```text
heap/
    Makefile  (to submit)
    add.c  (to submit)
    create.c  (to submit)
    del.c  (to submit)
    heap.h
    pop.c  (to submit)
    print.c  (to submit)
```

## Build requirements

**Makefile targets**

- `library` — Produce the libheap.a library
- `clean` — Delete everything produced by make

**Authorized functions** — `malloc(3)`, `calloc(3)`, `realloc(3)`, `free(3)`, `putchar(3)`, `assert(3)`, `printf(3)`

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

In computer science, a heap is a specialized tree-based data structure which is essentially an almost complete tree that satisfies the heap property: in a max heap, for any given node C, if P is a parent node of C, then the key (the value) of P is greater than or equal to the key of C.

You can see below an illustration of a max heap:

```text
         9
       /   \
      8     5
    /  \   / \
   6    7 1   4
  / \  /
 0   3 2
```

Here, you are going to implement a heap using a vector. This heap is a binary max-heap.

As a reminder, remember that for a node at position i, its left child will be at position 2i + 1 and its right one at position 2i + 2.

The structure used for this exercise is the following:

```c
struct heap
{
    size_t size;
    size_t capacity;
    int *array;
};
```

The cases where heap is `NULL` will not be tested.

For this exercise, we provide you a `heap.h` file. You do not have to edit this file: during the tests it will be overwritten anyway.

Notes:

- Manage the memory wisely.
- Test your code and always check tricky input instances.

## 2 Create

**Filename** — `create.c`

Write the following function:

```c
struct heap *create_heap(void);
```

This function initializes the heap. It returns an allocated heap with a size initialized to 0, and an array with a capacity of 8. If any error occurs, you should return `NULL`.

## 3 Add

### 3.1 Implementation

**Filename** — `add.c`

Write the following function:

```c
void add(struct heap *heap, int val);
```

This function adds a new value to the heap by creating a new slot in it. If the heap is full, add will automatically double its capacity.

### 3.2 Illustration

Before the insertion:

```text
    8
   / \
  6   4
 / \
1   3
```

After the insertion of 10:

```text
    10
   /  \
  6    8
 / \  /
1   3 4
```

## 4 Pop

### 4.1 Implementation

**Filename** — `pop.c`

Write the following function:

```c
int pop(struct heap *heap);
```

This function returns the root of the heap and deletes it. If the heap is empty, the program stops with an Assertion Failed. If the heap’s size is lower than half its capacity pop will automatically reduce its capacity by half, but never less than 8.

### 4.2 Illustration

Before the deletion:

```text
    10
   /  \
  6    8
 / \  /
1   3 4
```

After the deletion of 10:

```text
    8
   / \
  6   4
 / \
1   3
```

## 5 Delete

**Filename** — `del.c`

Write the following function:

```c
void delete_heap(struct heap *heap);
```

This function removes the heap and all its elements. After it has been called, the heap will not be usable anymore.

## 6 Print

**Filename** — `print.c`

Write the following function:

```c
void print_heap(const struct heap *heap);
```

This function displays on the standard output all the elements of the heap with a pre-order depth first traversal, separated by spaces, ending with a newline character ('\n').

```text
    8
   / \
  6   4
 / \
1   3
```

The output format for the max heap above is:

```console
42sh$ ./print_heap | cat -e
8 6 1 3 4$
```

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.

You may include the standard declaration headers for explicitly authorized functions. Other library calls remain restricted.
