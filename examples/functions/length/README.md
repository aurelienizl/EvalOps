## Objective

Implement `size_t my_length(const char *text)` in `src/length.c`.
Count bytes before the first null byte. The input is always a valid C string.
Do not define a main function or print anything.

Submit this interface in `include/length.h` and include it using
`#include "include/length.h"`. The grader supplies its own copy and driver.

```c
#ifndef LENGTH_H
#define LENGTH_H
#include <stddef.h>
size_t my_length(const char *text);
#endif
```

## Submission

Submit only `include/length.h` and `src/length.c`.

Compiler flags are `-std=c99 -Wall -Wextra -Werror -pedantic -fsanitize=address -fno-omit-frame-pointer -fno-builtin -no-pie`.

Do not call `strlen` or `strnlen`. Use at most 100 characters per line, no tabs and no trailing whitespace.
