Read signed decimal integers from standard input until EOF. Values are separated by whitespace. For each integer n from 0 through 93, print F(n) in decimal. For any other integer print INVALID. Continue after invalid values.

F(0) = 0, F(1) = 1. Each later term is the sum of the preceding two terms. Use an integer type large enough for the final term.

Print one result per line, including a final newline. Print nothing for empty input. Inputs fit a signed 32-bit integer.

Example input
4 6 -2

Expected output
3
8
INVALID
