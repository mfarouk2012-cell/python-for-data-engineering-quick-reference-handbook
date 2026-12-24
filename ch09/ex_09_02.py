from hour import lab, read

with lab("first") as p:
    print(p.load("first", read()))
    for table in ("ledger", "history"):
        print(p.query("SELECT count(*) FROM " + table))
