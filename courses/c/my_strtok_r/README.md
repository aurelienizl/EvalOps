# my_strtok_r

## File tree

```text
my_strtok_r/
    my_strtok_r.c  (to submit)
    my_strtok_r.h  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

In this exercise, you will have to implement the `strtok_r`(3) function which will be useful when you will have to lex a stream of data into tokens.

```c
char *my_strtok_r(char *str, const char *delim, char **saveptr);
```

You have to lex a string into a sequence of tokens. In the first call, the string to process must be str.

For consecutive calls processing the same string, str should be `NULL` and saveptr should be used to save the previous states.

For further information, do not hesitate to consult the man page.

> **Be careful!** The file you will submit must contain at least the `my_strtok_r` function, but can contain other static functions if you need. Do not push a main, otherwise we will not be able to test your function.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
