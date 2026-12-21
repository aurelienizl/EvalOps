# Binary Tree — Dynamic Implementation

## File tree

```text
binary_tree_dynamic/
    *  (to submit)
    Makefile  (to submit)
    binary_tree.h
```

## Build requirements

**Makefile targets**

- `library` — Produces the libbinary_tree.a library
- `clean` — Deletes everything produced by make

**Authorized functions** — `printf(3)`

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`, `limits.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

In this exercise you will implement some useful functions to work on binary trees. Your binary tree will have its nodes labeled with int values, and is implemented using the following structure:

```c
struct binary_tree
{
    int data;
    struct binary_tree *left;
    struct binary_tree *right;
};
```

The `NULL` pointer represents an empty tree.

## 2 Size

```c
int size(const struct binary_tree *tree);
```

This function returns the size (number of nodes) of tree.

## 3 Height

```c
int height(const struct binary_tree *tree);
```

This function returns the height of tree.

## 4 Depth-first traversal

```c
void dfs_print_prefix(const struct binary_tree *tree);
void dfs_print_infix(const struct binary_tree *tree);
void dfs_print_postfix(const struct binary_tree *tree);
```

These functions, also known as Depth-first traversal, display the labels of the nodes of tree in the specified order when doing a left-to-right traversal. They print the values separated with a space and a trailing white space and NO line feed.

For example, the output could look like this:

```console
42sh$ ./example | cat -e
1 2 3 42sh$
```

If the tree is empty, you have to print an empty string.

```console
42sh$ ./example | cat -e
42sh$
```

## 5 Is perfect

```c
int is_perfect(const struct binary_tree *tree);
```

This function returns 1 if the tree tree is perfect, 0 otherwise.

## 6 Is complete

```c
int is_complete(const struct binary_tree *tree);
```

This function returns 1 if the tree tree is complete, 0 otherwise.

## 7 Is degenerate

```c
int is_degenerate(const struct binary_tree *tree);
```

This function returns 1 if the tree tree is a degenerate tree, 0 otherwise.

A degenerate tree is a tree where each node has at most one child.

## 8 Is full

```c
int is_full(const struct binary_tree *tree);
```

This function returns 1 if the tree tree is full, 0 otherwise.

A full binary tree is a tree where each node is either a leaf or has two child.

## 9 Is BST

```c
int is_bst(const struct binary_tree *tree);
```

This function returns 1 if all nodes in the binary tree tree are sorted according to a total order (the tree is a binary search tree), 0 otherwise.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.

You may include the standard declaration headers for explicitly authorized functions. Other library calls remain restricted.

Height counts edges. An empty tree has height −1. A single node has height zero.

The wildcard allows C source and header files only. Include at least one source file and the required Makefile.
