# Eight-Point Snowflake

## File tree

```text
snowflake/
    snowflake.c  (to submit)
```

## Objective

With no arguments, print the picture below (radius 4). With one argument, use that radius instead. The argument is always a single digit from 2 through 9. You can subtract `'0'` from the digit to get its value. No other inputs are tested.

Use a square of side `2 * n + 1`. Its center is at row and column `n`, counting from zero. Omit spaces after the last visible character on each line.

Draw an eight-point snowflake of radius `n`. The middle row has `n` dashes on each side of a star. In every other row, put a vertical bar in the center. At distance `d` rows above the middle, put a backslash `d` columns left of center and a slash `d` columns right. Below the middle, swap the two slashes. Leave every other cell blank.

## Expected output

```text
\   |   /
 \  |  /
  \ | /
   \|/
----*----
   /|\
  / | \
 /  |  \
/   |   \
```

Print with `printf` on standard output. Use ordinary spaces, no tabs or trailing spaces. End every line with one newline, including the last. Read no input, print nothing on standard error and return 0.

## Build requirements

**Authorized function** — `printf(3)`

**Authorized headers** — `stdio.h`, `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — Required

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
