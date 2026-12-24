from hour import audit, lab, summarize

with lab("fixed") as p:
    rows = p.rows()
    rows[1] = rows[0]
    print(summarize(rows))
    print(audit(rows))
