from standard import cases, prepare

prepare(["my_memcmp.c"])
cases(
    "Zero bytes", "Unsigned order", "Interior zeros", "First mismatch", "Exact buffers"
)
