# my_strcasecmp

## File tree

```text
my_strcasecmp/
    my_strcasecmp.c  (to submit)
    my_strcasecmp.h
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

You must implement the following `my_strcasecmp` function :

```c
int my_strcasecmp(const char *s1, const char *s2);
```

This function must reproduce the behaviour of `strcasecmp(3)` described in section 3 of the man.

Concerning the return value, what matters is that it is inferior, equal or superior to zero respectively its actual value is not important.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.
