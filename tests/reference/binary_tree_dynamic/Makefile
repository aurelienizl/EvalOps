SRC = $(wildcard *.c)
OBJ = $(SRC:.c=.o)
CFLAGS = -std=c99 -pedantic -Werror -Wall -Wextra -Wvla
library: $(OBJ)
	ar rcs libbinary_tree.a $(OBJ)
clean:
	rm -f $(OBJ) libbinary_tree.a
