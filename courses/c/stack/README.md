## Objective

Implement an integer stack. Start empty and process one command per line until EOF. There are at most **1,024 commands**. Values fit a signed 32-bit integer.

## Commands

| Command | Behavior |
| --- | --- |
| `PUSH x` | Put x on top. Print nothing. |
| `POP` | Remove and print the top value. |
| `PEEK` | Print the top value without removing it. |
| `SIZE` | Print the number of stored values. |
| `CLEAR` | Remove everything. Print nothing. |

On an empty stack, `POP` and `PEEK` print `EMPTY`. Each result must end with one newline. All commands are valid. Do not print prompts.

### Example input

```text
PUSH 3
PUSH 7
POP
SIZE
```

### Expected output

```text
7
1
```

## Submission

Submit only `main.c`.

Compiler flags are `-std=c99 -Wall -Wextra -Werror -pedantic -fsanitize=address -fno-omit-frame-pointer -fno-builtin -no-pie`.
