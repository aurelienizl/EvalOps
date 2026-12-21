# Hash Map

## File tree

```text
hash_map/
    hash.c
    hash_map.c  (to submit)
    hash_map.h
```

## Build requirements

**Authorized functions** — `malloc(3)`, `realloc(3)`, `calloc(3)`, `free(3)`, `printf(3)`, `puts(3)`, `putchar(3)`, `strcmp(3)`

**Authorized headers** — `err.h`, `errno.h`, `assert.h`, `stddef.h`, `stdbool.h`

**Required compiler flags** — `-std=c99 -pedantic -Werror -Wall -Wextra -Wvla`

**Main function** — None

## 1 Goal

In this exercise, you will implement a hash map (a.`k.a`. a dictionary).

> “In computing, a hash table (hash map) is a data structure that implements an associative array abstract data type, a structure that can map keys to values. A hash table uses a hash function to compute an index, also called a hash code, into an array of buckets or slots, from which the desired value can be found. During lookup, the key is hashed and the resulting hash indicates where the corresponding value is stored.” — [Wikipedia](https://en.wikipedia.org/wiki/Hash_table)

The file `hash_map.h` provides function prototypes as well as data structure definitions. The hash function is in the provided `hash.c` file. You are highly encouraged to change the hash function to see its effects on the data structure’s performance.

```c
struct pair_list
{
    const char *key;
    char *value;
    struct pair_list *next;
};
```

```c
struct hash_map
{
    struct pair_list **data;
    size_t size;
};
```

> **Be careful!** You MUST use the above structures as is.

### 1.1 hash_map_init

**Filename** — `hash_map.c`

```c
struct hash_map *hash_map_init(size_t size);
```

Returns an empty `hash_map` of size size. If an allocation fails, returns `NULL`.

### 1.2 hash_map_insert

**Filename** — `hash_map.c`

```c
bool hash_map_insert(struct hash_map *hash_map, const char *key, char *value,
                     bool *updated);
```

Inserts the key/value pair in `hash_map`. If two keys have the same hash value, you are expected to resolve the conflict by chaining them. Meaning you must use a linked list for the colliding elements and add the new element at the head of the list.

If this key is already present in the structure, the old value associated with the key is to be updated and the value held by updated must be set to true. Otherwise, it must be set to false. If an allocation fails, the function should return false and the value held by updated should not be changed. updated might be `NULL`.

Finally, if the computed hash value is higher than the map size, you should use the remainder of the computed hash and the map’s size.

#### 1.2.1 Example

If we insert "SKI" and then "ACU", there is a collision, and the two elements need to be chained:

```text
   _____________
0 |             |
1 |             |
2 |             |
3 | SKI(winter) |
4 |             |
5 |             |
6 |             |
  |_____________|
```

```text
   _____________
0 |             |
1 |             |
2 |             |
3 |   ACU(51)   | -> SKI(winter)
4 |             |
5 |             |
6 |             |
  |_____________|
```

### 1.3 hash_map_free

**Filename** — `hash_map.c`

```c
void hash_map_free(struct hash_map *hash_map);
```

Free all resources allocated by `hash_map`, including the pointer passed to the function.

### 1.4 hash_map_dump

**Filename** — `hash_map.c`

```c
void hash_map_dump(struct hash_map *hash_map);
```

Prints on the standard output the whole dictionary. The elements are to be printed in the same order as they appear in the array and each list must be separated by a line feed. When one of the lists is empty, you must skip it.

In case of a slot containing multiple key/value pairs, each pair must be separated by a comma followed by a space. Note that the comma should not appear at the end of the line.

In case of an empty list, it must be ignored.

Last but not least, each pair must be printed as follows:

```text
key: value
```

#### 1.4.1 Example

Let’s suppose our dictionary looks like the following one (values are within parentheses) and that "ACU" was added after "SKI":

```text
   _____________
0 |             |
1 |   TARAN(W)  |
2 |             |
3 |   ACU(51)   | -> SKI(winter)
4 |             |
5 |    C(42)    |
6 |   42(life)  |
  |_____________|
```

A call to `hash_map_dump` should print the following result on the standard output:

```console
42sh$ ./hash_map_dump | cat -e
TARAN: W$
ACU: 51, SKI: winter$
C: 42$
42: life$
```

### 1.5 hash_map_get

**Filename** — `hash_map.c`

```c
const char *hash_map_get(const struct hash_map *hash_map, const char *key);
```

Return the value associated to key in `hash_map`.

Return `NULL` if the key was not found.

#### 1.5.1 Example

```c
hash_map_insert(my_hash, "test", "42", NULL);
/* do some clever stuff */
hash_map_get(my_hash, "test"); // == "42"
```

### 1.6 hash_map_remove

**Filename** — `hash_map.c`

```c
bool hash_map_remove(struct hash_map *hash_map, const char *key);
```

Remove key and its associated value from `hash_map`. You have to free the removed `pair_list` but not its contained value and key.

Return false if the key was not found, true otherwise.

## Evaluation conventions

Use the downloadable .clang-format with Clang 14. Limit each source file to 10 exported function definitions (static helpers are excluded) and one exported variable. Limit each function to four parameters and 60 body lines excluding blank lines, comments and outer braces. Use include guards containing the uppercase header filename with punctuation replaced by underscores. Avoid explicit casts, builtins, goto, assembly and multiple declarations per statement except in a for initializer. Use typedef only for function pointers. Parenthesize sizeof operands and use continue for empty loops. Suggestions carry no score penalty. The grader uses AddressSanitizer and UndefinedBehaviorSanitizer.

Submit the marked files. The grader supplies unmarked dependencies and replaces any submitted copies.

You may include the standard declaration headers for explicitly authorized functions. Other library calls remain restricted.

Use the supplied hash.c and hash_map.h. Their hash function reproduces the example bucket positions.
