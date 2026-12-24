#include <stdio.h>

static int magnitude(int value)
{
    return value < 0 ? -value : value;
}

static char pixel(int x, int y, int n)
{
    int a = magnitude(x);
    int b = magnitude(y);
    if ((a == 0 || a == n) && (b == 0 || b == n))
        return '*';
    if (a + b == n)
        return 'o';
    if (x == 0)
        return '|';
    if (y == 0)
        return '-';
    if (x == y)
        return '\\';
    if (x == -y)
        return '/';
    return ' ';
}

int main(int argc, char **argv)
{
    int n = argc == 2 ? argv[1][0] - '0' : 5;
    for (int y = -n; y <= n; y++)
    {
        int end = n;
        while (pixel(end, y, n) == ' ')
            end--;
        for (int x = -n; x <= end; x++)
            printf("%c", pixel(x, y, n));
        printf("\n");
    }
    return 0;
}
