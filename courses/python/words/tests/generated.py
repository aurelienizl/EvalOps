from collections import Counter

from evalops import rng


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
