# Dlist Advanced

## File tree

```text
dlist_advanced/
    *  (to submit)
    Makefile  (to submit)
    dlist.h
```

## Build requirements

**Makefile targets**

- `library` — Produce the libdlist.a library
- `clean` — Delete everything produced by make

**Authorized functions** — `calloc(3)`, `free(3)`, `malloc(3)`, `printf(3)`, `putchar(3)`, `puts(3)`

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

> **Be careful!** This exercise is the next step after having completed the dlist exercise. You need to follow the same specification described in the Preambule part of dlist’s subject.

In this step, you will manipulate doubly linked lists in a more advanced way.

### 1.1 Threshold 4

#### 1.1.1 dlist_shift

```c
void dlist_shift(struct dlist *list, int offset);
```

Shift the list (by looping) of |offset| elements (where |x| is the absolute value of x). This shift is a left shift if offset is negative and is a right shift if offset is positive.

Example:

```text
list1 = [1,2,3,4,5]
/* Shift 1 */
list1 = [5,1,2,3,4]
```

```text
list2 = [2,4,6,8,10]
/* Shift -7 */
list2 = [6,8,10,2,4]
```

#### 1.1.2 dlist_add_sort

```c
int dlist_add_sort(struct dlist *list, int element);
```

Add element, keeping list sorted in increasing order. This will only be tested with an already sorted list. If any argument is invalid, return -1. Otherwise, return 1.

#### 1.1.3 dlist_remove_eq

```c
int dlist_remove_eq(struct dlist *list, int element);
```

Remove the first element equal to element. Return 1 if an element has been removed, 0 otherwise.

#### 1.1.4 dlist_copy

```c
struct dlist *dlist_copy(const struct dlist *list);
```

Return a deep copy of list: each element of the list must be copied. If anything goes wrong, return `NULL`.

### 1.2 Threshold 5

#### 1.2.1 dlist_sort

```c
void dlist_sort(struct dlist *list);
```

Sort list in increasing order with the algorithm of your choice. A simple bubble sort should do the trick.

#### 1.2.2 dlist_merge

```c
void dlist_merge(struct dlist *list1, struct dlist *list2);
```

Merge two sorted lists. The result of the merge must be a sorted list. list2 must be emptied. The lists are sorted in increasing order.

Before:

```text
list1 = [1,4,7,8]
list2 = [2,5,6,7]
```

After:

```text
List1 = [1,2,4,5,6,7,7,8]
List2 = []
```

### 1.3 Threshold 6

#### 1.3.1 dlist_levenshtein

```c
unsigned int dlist_levenshtein(struct dlist *list1, struct dlist *list2);
```

Returns the levenshtein distance between list1 and list2.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.

You may include the standard declaration headers for explicitly authorized functions. Other library calls remain restricted.

Use the same node layout as dlist. The library must export the seven advanced operations.

The wildcard allows C source and header files only. Include at least one source file and the required Makefile.
