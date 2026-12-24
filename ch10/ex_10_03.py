from hour import lab, record

with lab("fixed") as p:
    p.load("older", [record()])
    print(p.totals())
    print(p.query("SELECT max(rev) FROM latest"))
