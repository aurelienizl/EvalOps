from standard import cases, prepare

prepare(["my_strcpy.c"])
cases("Empty", "One byte", "Embedded zero", "Long mixed data", "Exact allocation")
