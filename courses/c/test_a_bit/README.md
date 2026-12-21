# Test a Bit

## File tree

```text
test_a_bit/
    is_set.c  (to submit)
    is_set.h  (to submit)
    test.c
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

Write the `is_set` function that returns true if the nth bit is set, false otherwise.

> **Be careful!** n is 1-based and will always be greater than zero.

```c
unsigned int is_set(unsigned int value, unsigned char n);
```

## 2 Example

```c
#include <stdio.h>
#include "is_set.h"

int main(void)
{
    printf("%d\n", is_set(24, 4));
    printf("%d\n", is_set(24, 3));
    return 0;
}
```

```console
42sh$ gcc -Wall -Werror -std=c99 -Wextra -Wvla -pedantic test.c is_set.c -o is_set_example
42sh$ ./is_set_example
1
0
```

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.
