Implement an integer stack. Start empty and process one command per line until EOF. There are at most 1,024 commands. Values fit a signed 32-bit integer.

PUSH x   Put x on top. Print nothing.
POP      Remove and print the top value.
PEEK     Print the top value without removing it.
SIZE     Print the number of stored values.
CLEAR    Remove everything. Print nothing.

POP and PEEK on an empty stack print EMPTY. Each result must end with one newline. All commands are valid. Do not print prompts.

Example input
PUSH 3
PUSH 7
POP
SIZE

Expected output
7
1
