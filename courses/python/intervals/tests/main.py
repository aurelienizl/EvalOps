import evalops as lab
import generated
from standard import prepare

prepare(["main.py"])
lab.test("Shared endpoint", stdin="6 8\n1 3\n3 5\n", stdout="1 5\n6 8\n")
lab.test("Containment", stdin="2 3\n1 10\n4 5\n", stdout="1 10\n")
lab.test("Bridge", stdin="-4 -1\n3 5\n-2 4\n", stdout="-4 5\n")
lab.test("Duplicate points", stdin="0 0\n0 0\n1 1\n", stdout="0 0\n1 1\n")
lab.test("Single interval", stdin="-5 -2\n", stdout="-5 -2\n")
lab.test("Empty input", stdin="", stdout="")
lab.generated("Mixed data", generated.intervals)
