"""Combine the course's shared checks, private cases, and a custom test."""
import evalops as lab
from standard import prepare

prepare()
lab.cases()
text = "a" * lab.settings["long_length"]
lab.test("Long input", args=[text], stdout=f"{len(text)}\n", private=True)
