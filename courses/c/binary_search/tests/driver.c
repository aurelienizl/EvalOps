#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <ctype.h>
#include <fnmatch.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
int binary_search(const int[], int, int);
int main(int argc, char **argv)
{
    assert(argc == 3);
    int id = atoi(argv[1]);
    srand(atoi(argv[2]));

    int a[] = { INT_MIN, -10, -1, 0, 3, 7, INT_MAX };
    if (id == 0)
        assert(binary_search(a, 0, 1) == -1);
    if (id == 1)
    {
        assert(binary_search(a, 1, INT_MIN) == 0);
        assert(binary_search(a, 1, 0) == -1);
    }
    if (id == 2)
    {
        assert(binary_search(a, 7, INT_MAX) == 6);
        assert(binary_search(a, 7, INT_MIN) == 0);
    }
    if (id == 3)
        for (int n = 2; n <= 7; n++)
            for (int i = 0; i < n; i++)
                assert(binary_search(a, n, a[i]) == i);
    if (id == 4)
        for (int x = -12; x <= 10; x++)
        {
            int pos = -1;
            for (int i = 1; i < 6; i++)
                if (a[i] == x)
                    pos = i - 1;
            assert(binary_search(a + 1, 5, x) == pos);
        }
    if (id == 5)
    {
        int b[] = { 1, 1, 2, 2, 2, 5 };
        int i = binary_search(b, 6, 2);
        assert(i >= 2 && i <= 4);
    }
    if (id == 6)
    {
        int n = 131071;
        int *b = malloc(n * sizeof(int));
        for (int i = 0; i < n; i++)
            b[i] = i * 2;
        for (int i = 0; i < 20000; i++)
        {
            int x = rand() % n;
            assert(binary_search(b, n, x * 2) == x);
            assert(binary_search(b, n, x * 2 + 1) == -1);
        }
        free(b);
    }
    return 0;
}
