# Binary Cipher

## File tree

```text
binary_cipher/
    binary_cipher.h
    rol_crypt.c  (to submit)
    xor_crypt.c  (to submit)
```

## Build requirements

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

In this exercise, you will be use bitwise operators to manipulate the given data. You will need to implement two functions :

- One to cipher texts using the xor operator.
- One to cipher texts by using bit rotations.

Where data is a pointer to the data that will be ciphered of length `data_len`. The key is given by the key pointer of length `key_len`. The length of the given key can be shorter than the given data. If such is the case, continue ciphering the text from the start of the key. The key is repeated as many times as necessary to have the same length as the data. Each byte of the data is combined with the corresponding byte of the key.

The data must be modified in-place.

## 2 my_xor_crypt

The prototype is the following:

```c
/*
** XOR byte by byte the data of size data_len with the key of size
** key_len.
*/
void my_xor_crypt(void *data, size_t data_len, const void *key, size_t key_len);
```

Example:

```c
char text[] = "Example";
my_xor_crypt(text, 7, "KEY", 3)
```

```text
message :  E       x   a   m   p   l   e
key :      K       E   Y   K   E   Y   K
result : E^K    x^E a^Y m^K p^E l^Y e^K
```

## 3 my_rol_crypt

The prototype is the following:

```c
/*
** Rotate byte by byte the data of size data_len with the key of size
** key_len.
** Rotating a byte by another means adding them together with potential
** overflow.
*/
void my_rol_crypt(void *data, size_t data_len, const void *key, size_t key_len);
```

Example:

```text
message :  E       x   a   m   p   l   e
key :      K       E   Y   K   E   Y   K
result : E+K    x+E a+Y m+K p+E l+Y e+K
```

As the security of the data is not the objective here, you can leave the data and the key written in clear in the code.

You should work on the data using unsigned char.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.
