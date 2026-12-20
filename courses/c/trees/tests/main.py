import evalops as lab
import generated
from standard import prepare

prepare(["main.c"])
lab.test(
    "Empty tree", stdin="PRINT\nHEIGHT\nSIZE\nFIND 0\n", stdout="EMPTY\n0\n0\nNO\n"
)
lab.test(
    "Single root",
    stdin="INSERT -7\nHEIGHT\nFIND -7\nPRINT\nSIZE\n",
    stdout="1\nYES\n-7\n1\n",
)
lab.test(
    "Duplicate keys",
    stdin="INSERT 8\nINSERT 6\nINSERT 8\nINSERT 6\nSIZE\nHEIGHT\nPRINT\n",
    stdout="2\n2\n6 8\n",
)
lab.test(
    "Traversal and search",
    stdin="INSERT 7\nINSERT 3\nINSERT 11\nINSERT 5\nINSERT 9\nFIND 5\nFIND 4\nFIND 9\nPRINT\nHEIGHT\n",
    stdout="YES\nNO\nYES\n3 5 7 9 11\n3\n",
)
lab.test(
    "Integer ordering",
    stdin="INSERT 0\nINSERT 2147483647\nINSERT -2147483648\nPRINT\nFIND -1",
    stdout="-2147483648 0 2147483647\nNO\n",
)
lab.test(
    "Left chain",
    stdin="INSERT 8\nINSERT 6\nINSERT 4\nINSERT 2\nHEIGHT\nPRINT\n",
    stdout="4\n2 4 6 8\n",
)
lab.generated("Increasing keys", generated.chain)
lab.generated("Changing tree shape", generated.trees)
