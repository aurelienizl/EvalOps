# Heap Sort

## File tree

```text
heap_sort/
    heap_sort.c  (to submit)
    heap_sort.h  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

In this exercise you will have to implement two algorithms about the heap data structure: heapify and `heap_sort`.

The main idea behind heapify is to construct a max-heap. A max-heap is a complete binary tree whose biggest value is at the root and in which each children is smaller than its parent.

`heap_sort` is an algorithm to sort a list by using heapify. You need to swap the root of the heap with the last element of it, placing the biggest element of the array at the end. Then, you need to transform again the n - 1 first elements of the heap repeat the process on them until you get the list sorted.

## 2 Heapify

Write the following function:

```c
void heapify(int *array, size_t size);
```

This function transforms in place an integer array to a max-heap. It is useful when you need to update a list after swapping elements. For this exercise, you can assume that array will never be `NULL`.

## 3 Sort

Write the following function:

```c
void heap_sort(int *array, size_t size);
```

This function sorts the elements of the input integer array in place by ascending order using the heap sort algorithm. For this exercise, you can assume that array will never be `NULL`.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
