# my_strlowcase

## File tree

```text
my_strlowcase/
    my_strlowcase.c  (to submit)
    my_strlowcase.h  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

You must implement a function to changes all upper case ASCII letters into lower case. `NULL` pointer will not be tested.

```c
void my_strlowcase(char *str);
```

```c
#include <stdio.h>
#include "my_strlowcase.h"

int main(void)
{
    char str[] = "azerty1234XYZ &(";
    my_strlowcase(str);
    puts(str);
    return 0;
}
```

```console
42sh$ ./my_strlowcase | cat -e
azerty1234xyz &($
```

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.
