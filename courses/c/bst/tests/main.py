from standard import cases, prepare

prepare(
    ["bst.c", "bst.h", "bst_static.c", "bst_static.h"],
    functions=["malloc", "calloc", "free", "realloc"],
    prototypes='#include "bst.h"\nstruct bst_node *create_node(int value);\nstruct bst_node *add_node(struct bst_node *tree, int value);\nstruct bst_node *delete_node(struct bst_node *tree, int value);\nconst struct bst_node *find(const struct bst_node *tree, int value);\nvoid free_bst(struct bst_node *tree);\n#include "bst_static.h"\nstruct bst *init(size_t capacity);\nvoid add(struct bst *tree, int value);\nint search(struct bst *tree, int value);\nvoid bst_free(struct bst *tree);\n',
)
cases(
    "Null operations",
    "Node construction",
    "Insertion and lookup",
    "Leaf deletion",
    "Single child",
    "Root predecessor",
    "Missing key",
    "Sequential representation",
    "Sparse right growth",
    "Sparse left growth",
    "Unbalanced deletion",
    "Extreme values",
)
