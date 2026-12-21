# my_itoa

## File tree

```text
my_itoa/
    my_itoa.c  (to submit)
    my_itoa.h  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

You must implement the following `my_itoa` function:

```c
char *my_itoa(int value, char *s);
```

This function converts the integer passed as argument in its ASCII representation, and store it in s (without forgetting to end it by ‘\0’). The function returns the resulting string (the same as the one given by the argument s). Consider that the caller already allocated the space needed in s.

> **Tips** Your code does not have to work with the value `INT_MIN` (see `limits.h`).

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
