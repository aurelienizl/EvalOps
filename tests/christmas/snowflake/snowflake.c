#include <stdio.h>

int main(int argc, char **argv)
{
    int n = argc == 2 ? argv[1][0] - '0' : 4;
    for (int y = -n; y <= n; y++)
    {
        int d = y < 0 ? -y : y;
        if (d == 0)
        {
            for (int x = -n; x <= n; x++)
                printf("%c", x == 0 ? '*' : '-');
        }
        else
        {
            printf("%*c%*c%*c", n - d + 1, y < 0 ? '\\' : '/', d, '|', d,
                   y < 0 ? '/' : '\\');
        }
        printf("\n");
    }
    return 0;
}
