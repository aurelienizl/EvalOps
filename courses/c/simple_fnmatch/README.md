# Simple fnmatch

## File tree

```text
simple_fnmatch/
    simple_fnmatch.c  (to submit)
    simple_fnmatch.h
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

You have to implement a subset of the `fnmatch(3)` function from the standard C library, with the following signature.

```c
int simple_fnmatch(const char *pattern, const char *string);
```

The expected return value is 0 if there is a match between the pattern and the string, `FNM_NOMATCH` otherwise.

## 2 Requirements

Your function must accept and handle accurately:

- the `?` wildcard, matching any one character,
- the `*` wildcard, matching 0 or more characters,
- the escaping character `\\`.

Your function shall have the same behaviour as `fnmatch(3)` when called with an empty flags argument (the value 0).

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 function definitions and each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.
