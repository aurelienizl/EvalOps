# my_strstr

## File tree

```text
my_strstr/
    my_strstr.c  (to submit)
    my_strstr.h  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

Write a function that behave like `strstr(3)`. Your function must look for the first occurrence of the needle string within the haystack string, and return the index to the beginning of needle. If needle was not found, `my_strstr` must return -1.

```c
int my_strstr(const char *haystack, const char *needle);
```

If needle is empty, you must return 0. The case where only haystack is empty will not be tested.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
