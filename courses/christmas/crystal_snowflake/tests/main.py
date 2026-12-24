import evalops as lab
from standard import prepare

prepare(["crystal_snowflake.c"], functions=["printf"])


def picture(n):
    rows = []
    for y in range(-n, n + 1):
        row = [" "] * (2 * n + 1)
        if y:
            row[n] = "|"
            row[n + y] = "\\"
            row[n - y] = "/"
        else:
            row = list("-" * n + "*" + "-" * n)
        offset = n - abs(y)
        row[n - offset] = row[n + offset] = "o"
        if abs(y) == n:
            row[0] = row[n] = row[-1] = "*"
        elif not y:
            row[0] = row[-1] = "*"
        rows.append("".join(row).rstrip())
    return "\n".join(rows) + "\n"


lab.test("Default picture", stdout=picture(5))
for radius in range(2, 10):
    lab.test(f"Radius {radius}", args=[str(radius)], stdout=picture(radius))
