#include <stdlib.h>
#include <unistd.h>
static char rotate(char c, int n)
{
    int base = 0;
    int len = 26;
    if (c >= 'a' && c <= 'z')
        base = 'a';
    else if (c >= 'A' && c <= 'Z')
        base = 'A';
    else if (c >= '0' && c <= '9')
    {
        base = '0';
        len = 10;
    }
    else
        return c;
    return base + (c - base + n % len + len) % len;
}
int main(int argc, char **argv)
{
    if (argc < 2)
        return 0;
    int n = atoi(argv[1]);
    char c;
    int status = 0;
    while ((status = read(0, &c, 1)) > 0)
    {
        c = rotate(c, n);
        if (write(1, &c, 1) != 1)
            return 1;
    }
    return status < 0;
}
