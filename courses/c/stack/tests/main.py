import evalops as lab
import generated
from standard import prepare

prepare(["main.c"])
lab.test("Empty stack", stdin="POP\nPEEK\nCLEAR\nSIZE\n", stdout="EMPTY\nEMPTY\n0\n")
lab.test("Silent operations", stdin="PUSH 15\nPUSH 9\nCLEAR\n", stdout="")
lab.test(
    "Removal order",
    stdin="PUSH 8\nPUSH -3\nPUSH 0\nPOP\nPOP\nPOP\nPOP\n",
    stdout="0\n-3\n8\nEMPTY\n",
)
lab.test(
    "Read without removal",
    stdin="PUSH 3\nPEEK\nPEEK\nSIZE\nPOP\nSIZE\n",
    stdout="3\n3\n1\n3\n0\n",
)
lab.test(
    "Repeated values", stdin="PUSH 7\nPUSH 7\nSIZE\nPOP\nPEEK\n", stdout="2\n7\n7\n"
)
lab.test(
    "Clear and reuse",
    stdin="PUSH -9\nPUSH 5\nCLEAR\nPOP\nPUSH 4\nSIZE\nPOP",
    stdout="EMPTY\n1\n4\n",
)
lab.test(
    "Integer limits",
    stdin="PUSH -2147483648\nPUSH 2147483647\nPOP\nPOP\n",
    stdout="2147483647\n-2147483648\n",
)
lab.generated("Deep stack", generated.depth)
lab.generated("Mixed operations", generated.stack)
