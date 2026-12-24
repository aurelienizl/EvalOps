# Christmas Tree

## File tree

```text
christmas_tree/
    christmas_tree.c  (to submit)
```

## Objective

Run with no arguments. Reproduce the picture below exactly.

The star sits in column 10, counting from 1. Keep all three tiers centered. Watch the percent signs among the ornaments and the backslash at the end of each branch.

## Expected output

```text
         *
        /o\
       / * \
      /o + o\
     /_______\
       / % \
      /o * o\
     / +   + \
    /o   @   o\
   /___________\
      / * * \
     /o  %  o\
    / +  &  + \
   /o  *   *  o\
  /_____________\
        |#|
        |#|
      __|#|__
```

Print with `printf` on standard output. Use ordinary spaces, no tabs or trailing spaces. End every line with one newline, including the last. Read no input, print nothing on standard error and return 0.

## Build requirements

**Authorized function** — `printf(3)`

**Authorized headers** — `stdio.h`, `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — Required

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
