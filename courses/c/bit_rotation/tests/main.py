from standard import cases, prepare

prepare(["rol.c"])
cases("Zero rolls", "Wraparound", "Whole bytes", "All byte pairs")
