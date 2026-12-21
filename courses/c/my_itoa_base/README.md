# my_itoa_base

## File tree

```text
my_itoa_base/
    my_itoa_base.c  (to submit)
    my_itoa_base.h  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

You have to implement the following function:

```c
char *my_itoa_base(int n, char *s, const char *base);
```

This function should convert the integer n in its representation in base base and store this representation in s (without forgetting to end it by ‘\0’). The function returns the resulting string (the same as the one given by the argument s). Consider that the caller already allocated the space needed in s.

You need to handle negative numbers only in base 10.

The argument base is interpreted as follows: the i-th character of the string is the representation of the value i in the target base.

Base 1 is the only base you can leave behind. All other bases must be handled.

## 2 Examples

```c
my_itoa_base(42, s, "0123456789ABCDEF");
```

s will be equal to “2A”.

```c
my_itoa_base(32, s, "0123456789abcdef");
```

s will be equal “20”.

```c
my_itoa_base(12, s, "01");
```

s will be equal “1100”.

```c
my_itoa_base(80, s, "0123456");
```

s will be equal “143”.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
