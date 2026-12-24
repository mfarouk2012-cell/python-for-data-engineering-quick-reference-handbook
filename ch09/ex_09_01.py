from hour import lab, read

with lab("empty") as p:
    print(p.load("first", read()))
    print(p.query("SELECT delivery FROM ledger"))
    print(p.totals())
