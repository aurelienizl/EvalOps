import evalops as lab
import generated
from standard import prepare

prepare(["main.py"])
lab.test("Mixed case", stdin="Red, blue! RED.\n", stdout="red 2\nblue 1\n")
lab.test("Ties", stdin="zoo bat ant\n", stdout="ant 1\nbat 1\nzoo 1\n")
lab.test("Across lines", stdin="A b\nb c\nA a\n", stdout="a 3\nb 2\nc 1\n")
lab.test("Separators", stdin="can't_a4B\n", stdout="a 1\nb 1\ncan 1\nt 1\n")
lab.test("No words", stdin="234 ??\n", stdout="")
lab.test("Empty input", stdin="", stdout="")
lab.generated("Mixed data", generated.words)
