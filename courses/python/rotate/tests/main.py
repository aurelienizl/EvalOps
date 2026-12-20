import evalops as lab
import generated
from standard import prepare

prepare(["main.py"])
lab.test("Wrap around", stdin="2\n1 2 3 4 5\n", stdout="4 5 1 2 3\n")
lab.test("Reverse direction", stdin="-1\n3 4 5\n", stdout="4 5 3\n")
lab.test("Repeated values", stdin="0\n0 -2 -2\n", stdout="0 -2 -2\n")
lab.test("Full cycles", stdin="12\n1 2 3\n", stdout="1 2 3\n")
lab.test("Empty list", stdin="7\n\n", stdout="\n")
lab.test("Single value", stdin="-45\n9\n", stdout="9\n")
lab.generated("Mixed data", generated.rotate)
