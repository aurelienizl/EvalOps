# Crystal Snowflake

## File tree

```text
crystal_snowflake/
    crystal_snowflake.c  (to submit)
```

## Objective

With no arguments, print the picture below (radius 5). With one argument, use that radius instead. The argument is always a single digit from 2 through 9. You can subtract `'0'` from the digit to get its value. No other inputs are tested.

Use a square of side `2 * n + 1`. Its center is at row and column `n`, counting from zero. Omit spaces after the last visible character on each line.

Draw the eight rays from **Eight-Point Snowflake**. Add a diamond of lowercase `o` beads and turn the ends of the rays into stars. Apply these rules in order, taking the first match. Coordinates `x` and `y` start at zero in the center, with positive values to the right and down.

1. Print `*` at the center, the four corners and the midpoint of each outer edge.
2. Print `o` wherever `abs(x) + abs(y) == n`. A bead replaces a diagonal when they meet.
3. Print `|` on the vertical axis and `-` on the horizontal axis.
4. Print a backslash where `x == y` and a slash where `x == -y`.
5. Leave other cells blank.

Compute absolute values yourself. Try both even and odd radii to see where the beads land.

## Expected output

```text
*    *    *
 \  o|o  /
  \o | o/
  o\ | /o
 o  \|/  o
*----*----*
 o  /|\  o
  o/ | \o
  /o | o\
 /  o|o  \
*    *    *
```

Print with `printf` on standard output. Use ordinary spaces, no tabs or trailing spaces. End every line with one newline, including the last. Read no input, print nothing on standard error and return 0.

## Build requirements

**Authorized function** — `printf(3)`

**Authorized headers** — `stdio.h`, `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — Required

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
