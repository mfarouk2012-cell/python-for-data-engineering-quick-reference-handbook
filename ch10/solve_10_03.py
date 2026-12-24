from hour import lab, record

with lab("fixed") as p:
    p.load("older", [record(wh=90, rev=3)])
    print(p.totals())
    print(p.query("SELECT max(rev) FROM latest"))
