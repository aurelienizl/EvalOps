## Objective

Build an **unbalanced binary search tree** of distinct signed 32-bit integers. Start empty. Read up to 256 valid commands, one per line until EOF.

## Commands

| Command | Behavior |
| --- | --- |
| `INSERT x` | Insert x. Go left for smaller keys and right for larger keys. Ignore duplicates. Print nothing. |
| `FIND x` | Print `YES` if x is present, otherwise `NO`. |
| `SIZE` | Print the number of distinct keys. |
| `HEIGHT` | Print the number of nodes on the longest root-to-leaf path. An empty tree has height 0. |
| `PRINT` | Print an in-order traversal with one space between values, or `EMPTY` for an empty tree. |

Preserve the insertion order when building the tree. Do not rebalance. End each result with one newline and no trailing spaces.

### Example input

```text
INSERT 4
INSERT 2
INSERT 9
PRINT
HEIGHT
```

### Expected output

```text
2 4 9
2
```

## Submission

Submit only `main.c`.

Compiler flags are `-std=c99 -Wall -Wextra -Werror -pedantic -fsanitize=address -fno-omit-frame-pointer -fno-builtin -no-pie`.
