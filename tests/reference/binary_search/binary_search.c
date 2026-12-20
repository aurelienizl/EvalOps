int binary_search(const int *vec, int size, int elt)
{
    int lo = 0;
    while (lo < size)
    {
        int mid = lo + (size - lo) / 2;
        if (vec[mid] == elt)
            return mid;
        if (vec[mid] < elt)
            lo = mid + 1;
        else
            size = mid;
    }
    return -1;
}
