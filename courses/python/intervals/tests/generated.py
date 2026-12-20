from evalops import rng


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
