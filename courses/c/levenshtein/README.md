# Levenshtein Distance

## File tree

```text
levenshtein/
    levenshtein.c  (to submit)
    levenshtein.h
```

## Build requirements

**Authorized functions** — `malloc(3)`, `free(3)`

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

## 1 Goal

The Levenshtein distance represents the edition distance between two strings, meaning the number of atomic changes to do in order to get from one string to the other.

The three possible operations are:

- Insertion of a character (Wherever in the string)
- Deletion a character
- Substitution of a character

You have to code the function levenshtein with the following prototype:

```c
size_t levenshtein(const char *s1, const char *s2);
```

Mathematically, the Levenshtein distance between the i first characters of a string a and the j first characters of a string b is defined as:

```text
lev(i, j) = max(i, j)                       if min(i, j) = 0
          = min(lev(i - 1, j) + 1,
                lev(i, j - 1) + 1,
                lev(i - 1, j - 1) + cost)   otherwise

cost = 0 if a[i] = b[j], 1 otherwise
```

> **Tips** This formula uses 1-based arrays.

The three elements in the minimum correspond respectively to deletion (first element), insertion (second element) and match or mismatch (third element).

The recursive implementation is not compulsory. Your code won’t be tested with `NULL` strings.

## 2 Examples

For example, levenshtein("doom", "tools") = 3, the 3 changes are:

1. doom → toom (substitution of d to t)
2. toom → tool (substitution of m to l)
3. tool → tools (insertion of s)

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.

You may include the standard declaration headers for explicitly authorized functions. Other library calls remain restricted.
