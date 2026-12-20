import evalops as lab
from standard import prepare

prepare(["main.c"])
lab.test("Exact greeting", stdout="Hello, World!\n")
lab.test("Independent of input", stdin="visitor\n", stdout="Hello, World!\n")
