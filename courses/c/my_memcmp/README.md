# my_memcmp

## File tree

```text
my_memcmp/
    my_memcmp.c  (to submit)
    my_memcmp.h
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

You must implement the following `my_memcmp` function:

```c
int my_memcmp(const void *s1, const void *s2, size_t num);
```

This function must have the same behavior as the `memcmp(3)` function described in the third section of the man.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 function definitions and each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.
