"""Show only the first differing line. Keep all test input and context private."""

import json
from itertools import zip_longest


def visible(text):
    return json.dumps(text, ensure_ascii=True)[1:-1].replace(" ", "␠")


def diff(expected, actual):
    if expected == actual:
        return None
    for n, (want, got) in enumerate(
        zip_longest(expected.splitlines(True), actual.splitlines(True)), 1
    ):
        if want == got:
            continue
        a, b = want or "", got or ""
        # Use the same window and highlight the changed span on both sides.
        start = 0
        while start < min(len(a), len(b)) and a[start] == b[start]:
            start += 1
        tail = 0
        while tail < min(len(a), len(b)) - start and a[-1 - tail] == b[-1 - tail]:
            tail += 1

        def show(line, start=start, tail=tail):
            if line is None:
                return {"absent": True}
            left = max(0, start - 24)
            right = start + 56
            end = len(line) - tail
            return dict(
                before=("…" if left else "") + visible(line[left:start]),
                change=visible(line[start : min(end, right)]),
                after=visible(line[end:right]) + ("…" if len(line) > right else ""),
            )

        return {"line": n, "expected": show(want), "received": show(got)}
