unsigned char rol(unsigned char value, unsigned char roll)
{
    unsigned n = roll % 8;
    return (value << n) | (value >> (8 - n));
}
