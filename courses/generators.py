"""Private cases. Called once per accepted submission, outside student containers."""

from bisect import bisect_left
from random import SystemRandom

rng = SystemRandom()


def fibonacci():
    fib = [0, 1]
    while len(fib) < 94:
        fib.append(fib[-2] + fib[-1])
    indices = list(range(94)) + [-5, 94, 117]
    rng.shuffle(indices)
    for i in indices:
        yield str(i), fib[i] if 0 <= i < len(fib) else "INVALID"


def depth():
    values = rng.sample(range(-100000, 100000), 512)
    for x in values:
        yield f"PUSH {x}", None
    for x in reversed(values):
        yield "POP", x


def stack():
    values = []
    for _ in range(256):
        cmd = rng.choice(["PUSH"] * 4 + ["PEEK", "POP", "POP", "CLEAR", "SIZE"])
        if cmd == "PUSH":
            x = rng.randint(-10000, 10000)
            values.append(x)
            yield f"PUSH {x}", None
        elif cmd == "CLEAR":
            values.clear()
            yield cmd, None
        elif cmd == "SIZE":
            yield cmd, len(values)
        elif not values:
            yield cmd, "EMPTY"
        elif cmd == "POP":
            yield cmd, values.pop()
        else:
            yield cmd, values[-1]


def chain():
    start = rng.randint(-10000, 10000)
    for x in range(start, start + 254):
        yield f"INSERT {x}", None
    yield "HEIGHT", 254
    yield "SIZE", 254


def trees():
    # A new leaf attaches to the deeper of its predecessor and successor.
    keys = []
    depths = {}
    for _ in range(42):
        x = rng.randint(-40, 40)
        i = bisect_left(keys, x)
        if x not in depths:
            depths[x] = (
                1 + max(depths.get(k, 0) for k in keys[max(0, i - 1) : i + 1])
                if keys
                else 1
            )
            keys.insert(i, x)
        yield f"INSERT {x}", None
        yield "SIZE", len(keys)
        yield "HEIGHT", max(depths.values())
        y = rng.choice([x, rng.randint(-50, 50)])
        yield f"FIND {y}", "YES" if y in depths else "NO"
    yield "PRINT", " ".join(map(str, keys))


GENERATORS = {fn.__name__: fn for fn in (fibonacci, depth, stack, chain, trees)}


def generate(name):
    lines, answers = zip(*GENERATORS[name](), strict=True)
    return dict(
        stdin="".join(line + "\n" for line in lines),
        stdout="".join(f"{v}\n" for v in answers if v is not None),
    )
