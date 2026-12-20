#include "include/length.h"
#include <stdio.h>

int main(int argc, char **argv)
{
    if (argc == 3) {
        fprintf(stderr, "%zu\n", my_length(argv[1]));
        return 2;
    }
    if (argc != 2)
        return 1;
    printf("%zu\n", my_length(argv[1]));
    return 0;
}
