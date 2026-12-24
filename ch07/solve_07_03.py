from hour import audit, lab

with lab("fixed") as p:
    rows = p.rows()
    first = rows[0]
    rows[0] = ("A", *first[1:])
    print(len(rows), audit(rows))
