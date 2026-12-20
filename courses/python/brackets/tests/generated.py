from evalops import rng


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
