#include "my_strlowcase.h"
void my_strlowcase(char *str)
{
    for (; *str; str++)
        if (*str >= 'A' && *str <= 'Z')
            *str += 'a' - 'A';
}
