from hour import lab, snapshot

with lab("fixed") as p:
    rows = snapshot(p.stage())
    rows.pop()
    print(len(rows))
    print(rows == p.rows())
