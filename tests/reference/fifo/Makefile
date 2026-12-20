SRC = $(wildcard *.c)
OBJ = $(SRC:.c=.o)
CFLAGS = -std=c99 -pedantic -Werror -Wall -Wextra -Wvla
library: $(OBJ)
	ar rcs libfifo.a $(OBJ)
clean:
	rm -f $(OBJ) libfifo.a
