from standard import cases, prepare

prepare(["rol_crypt.c", "xor_crypt.c"])
cases(
    "XOR zero length",
    "XOR short key",
    "XOR longer key",
    "XOR binary data",
    "Addition zero length",
    "Addition overflow",
    "Addition longer key",
    "Addition binary data",
)
