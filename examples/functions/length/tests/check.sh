#!/bin/sh
# Alternative suite for this exercise. Select it with entrypoint: check.sh.
set -eu
. /suite/evalops.sh
lab layout include/length.h src/length.c
lab build gcc -std=c99 -Wall -Wextra -Werror -pedantic -fsanitize=address \
    -no-pie -I. src/length.c main.c -o answer

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
check_length() {
    label=$1
    text=$2
    printf '%s\n' "${#text}" > "$tmp/expected"
    if lab run ./answer "$text" > "$tmp/out" 2> "$tmp/err" &&
       test ! -s "$tmp/err" && cmp -s "$tmp/expected" "$tmp/out"; then
        lab check "$label" 0
    else
        lab check "$label" 1
    fi
}
check_length "Empty string" ""
check_length "Spaces" "a b c"
