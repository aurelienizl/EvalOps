# Binary Search in an Array

## File tree

```text
binary_search/
    binary_search.c  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

```c
int binary_search(const int vec[], int size, int elt);
```

When looking for an element in a sorted array, it is possible to get the result with a logarithmic complexity using dichotomy. Let us remind how dichotomy works:

- If the minimum and maximum indices of the sub-vector are equal or reversed (max <= min), the search is negative (we did not find the element).
- Otherwise, the middle element of the array is chosen as the pivot:
  - If the searched item is equal to the pivot, we return its position.
  - If the searched item is greater than the pivot, we restart the search on the sub-vector starting at the pivot + 1 position.
  - If the searched item is less than the pivot, we restart the search on the sub-vector ending at the pivot position.

## 2 Example

Search of 42 inside: [ 0 1 4 5 9 10 18 22 42 51 69 ]

```text
[ 0 1 4 5 9 10 18 22 42 51 69 ]
  <          ^              >
```

```text
[ 0 1 4 5 9 10 18 22 42 51 69]
                <     ^     >
```

Write the function that returns the index of the searched element in a sorted vector of integers, or -1 if it is not present. The size of the array will always be correct.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
