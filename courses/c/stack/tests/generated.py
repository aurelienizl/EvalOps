from evalops import rng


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
