from evalops import rng


def fibonacci():
    fib = [0, 1]
    while len(fib) < 94:
        fib.append(fib[-2] + fib[-1])
    indices = list(range(94)) + [-5, 94, 117]
    rng.shuffle(indices)
    for i in indices:
        yield str(i), fib[i] if 0 <= i < len(fib) else "INVALID"
