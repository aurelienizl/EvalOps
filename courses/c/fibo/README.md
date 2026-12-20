## Objective

Read signed decimal integers from standard input until EOF. Values are separated by whitespace. For each integer `n` from **0 through 93**, print the corresponding Fibonacci number in decimal.

- Start with `F(0) = 0` and `F(1) = 1`.
- Each later term is the sum of the preceding two terms.
- Use an integer type large enough for the final term.

## Input and output

Inputs fit a signed 32-bit integer. For values outside the supported range, print `INVALID` and continue. Print one result per line, including a final newline. Print nothing for empty input.

### Example input

```text
4 6 -2
```

### Expected output

```text
3
8
INVALID
```

## Submission

Submit only `main.c`.

Compiler flags are `-std=c99 -Wall -Wextra -Werror -pedantic -fsanitize=address -fno-omit-frame-pointer -fno-builtin -no-pie`.
