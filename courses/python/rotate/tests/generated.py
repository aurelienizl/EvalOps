from evalops import rng


def rotate():
    values = [str(rng.randint(-999, 999)) for _ in range(71)]
    steps = rng.randint(-1000000, 1000000)
    yield str(steps), None
    yield (
        " ".join(values),
        " ".join(values[(i - steps) % len(values)] for i in range(len(values))),
    )
