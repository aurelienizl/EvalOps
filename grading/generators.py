"""Private cases. Called once per accepted submission, outside student containers."""

from bisect import bisect_left
from collections import Counter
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


def rotate():
    values = [str(rng.randint(-999, 999)) for _ in range(71)]
    steps = rng.randint(-1000000, 1000000)
    yield str(steps), None
    yield (
        " ".join(values),
        " ".join(values[(i - steps) % len(values)] for i in range(len(values))),
    )


def words():
    tokens = rng.choices(["iris", "pine", "oak", "oakwood", "elm", "ash"], k=100)
    for token in tokens:
        yield (
            rng.choice([token.upper(), token.title(), token])
            + rng.choice([".", "!", "42"]),
            None,
        )
    counts = Counter(tokens)
    yield (
        "",
        "\n".join(
            f"{word} {counts[word]}"
            for word in sorted(counts, key=lambda w: (-counts[w], w))
        ),
    )


def brackets():
    cases = [("(" * 500 + ")" * 500, "YES")]
    for _ in range(30):
        expression = "x"
        for _ in range(rng.randint(2, 20)):
            left, right = rng.choice(["()", "[]", "{}"])
            expression = left + expression + right
        cases.append((expression, "YES"))
        wrong = rng.choice([c for c in ")]}" if c != expression[-1]])
        cases.append((expression[:-1] + wrong, "NO"))
    rng.shuffle(cases)
    yield from cases


def intervals():
    pairs = [(x, x + rng.randint(0, 9)) for x in rng.sample(range(-100, 100), 40)]
    merged = []
    for start, end in sorted(pairs):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    for i, (start, end) in enumerate(pairs):
        yield (
            f"{start} {end}",
            " ".join(map(str, merged[i])) if i < len(merged) else None,
        )


GENERATORS = {
    fn.__name__: fn
    for fn in (
        fibonacci,
        depth,
        stack,
        chain,
        trees,
        rotate,
        words,
        brackets,
        intervals,
    )
}


def generate(name):
    lines, answers = zip(*GENERATORS[name](), strict=True)
    return dict(
        stdin="".join(line + "\n" for line in lines),
        stdout="".join(f"{v}\n" for v in answers if v is not None),
    )
