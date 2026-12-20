import evalops as lab
import generated
from standard import prepare

prepare(["main.c"])
lab.test("Empty stream", stdout="")
lab.test("Starting terms", stdin="1 0 2 1\n", stdout="1\n0\n1\n1\n")
lab.test("Intermediate terms", stdin="15 9 23 31", stdout="610\n34\n28657\n1346269\n")
lab.test(
    "Integer precision",
    stdin="47 48 92 93\n",
    stdout="2971215073\n4807526976\n7540113804746346429\n12200160415121876738\n",
)
lab.test(
    "Range handling",
    stdin="-2147483648 94 0 2147483647 -1 5\n",
    stdout="INVALID\nINVALID\n0\nINVALID\nINVALID\n5\n",
)
lab.test("Whitespace and repeats", stdin="\n\t7  3\n7\t4 ", stdout="13\n2\n13\n3\n")
lab.generated("Complete range", generated.fibonacci)
