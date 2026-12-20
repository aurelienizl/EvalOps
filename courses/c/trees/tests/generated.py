from bisect import bisect_left

from evalops import rng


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
