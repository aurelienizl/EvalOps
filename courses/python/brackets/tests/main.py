import evalops as lab
import generated
from standard import prepare

prepare(["main.py"])
lab.test("Nesting", stdin="a[(b+c)]\n([)]\n", stdout="YES\nNO\n")
lab.test("Independent lines", stdin="(\n)\n", stdout="NO\nNO\n")
lab.test("No brackets", stdin="\nabc\n", stdout="YES\nYES\n")
lab.test("Unexpected closing", stdin="][\n[]]\n", stdout="NO\nNO\n")
lab.test("Mixed groups", stdin="{}[]({})\n{(})\n", stdout="YES\nNO\n")
lab.test("Consecutive pairs", stdin="()()[][]{}{}\n", stdout="YES\n")
lab.generated("Mixed data", generated.brackets)
