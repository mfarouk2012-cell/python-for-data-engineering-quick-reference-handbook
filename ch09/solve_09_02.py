from hour import lab, read

with lab("first") as p:
    print(p.load("copy", read()))
    for table in ("ledger", "history"):
        print(p.query("SELECT count(*) FROM " + table))
