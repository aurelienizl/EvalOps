#include "heap_sort.h"
static void swap(int *a, int *b)
{
    int tmp = *a;
    *a = *b;
    *b = tmp;
}
static void sift(int *a, size_t n, size_t i)
{
    while (i < n / 2)
    {
        size_t j = 2 * i + 1;
        if (j + 1 < n && a[j + 1] > a[j])
            j++;
        if (a[i] >= a[j])
            break;
        swap(a + i, a + j);
        i = j;
    }
}
void heapify(int *a, size_t n)
{
    for (size_t i = n / 2; i > 0; i--)
        sift(a, n, i - 1);
}
void heap_sort(int *a, size_t n)
{
    heapify(a, n);
    while (n > 1)
    {
        n--;
        swap(a, a + n);
        sift(a, n, 0);
    }
}
