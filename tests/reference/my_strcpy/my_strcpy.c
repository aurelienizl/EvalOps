char *my_strcpy(char *dest, const char *source)
{
    char *start = dest;
    while (*source)
    {
        *dest++ = *source++;
    }
    *dest = 0;
    return start;
}
