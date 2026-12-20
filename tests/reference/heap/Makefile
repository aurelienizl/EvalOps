SRC = $(wildcard *.c)
OBJ = $(SRC:.c=.o)
CFLAGS = -std=c99 -pedantic -Werror -Wall -Wextra -Wvla
library: $(OBJ)
	ar rcs libheap.a $(OBJ)
clean:
	rm -f $(OBJ) libheap.a
