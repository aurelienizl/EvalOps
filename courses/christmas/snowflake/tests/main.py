import evalops as lab
from standard import prepare

prepare(["snowflake.c"], functions=["printf"])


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
        rows.append("".join(row).rstrip())
    return "\n".join(rows) + "\n"


lab.test("Default picture", stdout=picture(4))
for radius in range(2, 10):
    lab.test(f"Radius {radius}", args=[str(radius)], stdout=picture(radius))
