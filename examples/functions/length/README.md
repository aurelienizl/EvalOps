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
