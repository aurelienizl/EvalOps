# my_strcmp

## File tree

```text
my_strcmp/
    my_strcmp.c  (to submit)
    my_strcmp.h  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

Write a function which has the same behavior as the `strcmp(3)` function described in the section 3 of man. Concerning the return value, as long as the value is inferior, equal or superior to zero respectively, the actual value does not matter.

```c
int my_strcmp(const char *s1, const char *s2);
```

Note that null pointers won’t be tested and you only have to handle ASCII characters from 0 to 127.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
