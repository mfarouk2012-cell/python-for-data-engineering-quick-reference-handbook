from hour import lab, snapshot

with lab("fixed") as p:
    rows = snapshot(p.stage())
    print(len(rows))
    print(rows == p.rows())
