# my_atoi

## File tree

```text
my_atoi/
    my_atoi.c  (to submit)
    my_atoi.h  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

You must implement the following `my_atoi` function :

```c
int my_atoi(const char *str);
```

This function converts the string argument into an int. The argument can be composed as follows (in this order):

- A (possibly empty) sequence of whitespace characters that will be discarded.
- An optional plus or minus sign.
- A nonempty sequence of digits.

In any other cases `my_atoi` must return 0.

Here are some precisions:

- If a digit is followed by a non-digit character, then you must return 0.
- Whitespaces are only allowed before the sign, if there is any whitespace between the sign and the digits, then you must return 0.
- There can only be one sign, if there are two or more signs, return 0.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
