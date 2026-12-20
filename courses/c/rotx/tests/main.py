import evalops as lab
from standard import prepare

prepare(["rotx.c"], functions=["read", "write", "atoi"])

lab.test("No argument", stdin="ABC 123")
lab.test("No input", args=["8"])
for label, step in [
    ("Identity", 0),
    ("Upper bound", 1),
    ("Lower bound", -1),
    ("Mixed cycles", 26),
    ("Decimal wrap", 10),
    ("Large positive", 1037),
    ("Large negative", -1009),
]:
    data = "aAzZ 0123456789? !\n" + "".join(
        chr(lab.rng.randrange(32, 127)) for _ in range(500)
    )
    table = {}
    for group in (
        "abcdefghijklmnopqrstuvwxyz",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "0123456789",
    ):
        offset = step % len(group)
        table.update(str.maketrans(group, group[offset:] + group[:offset]))
    lab.test(label, args=[str(step)], stdin=data, stdout=data.translate(table))
lab.test("Read error", command=["sh", "-c", "exec ./answer 1 <&-"], exit=1)
lab.test(
    "Write error",
    command=["sh", "-c", "exec ./answer 1 >/dev/full"],
    stdin="abc",
    exit=1,
)
