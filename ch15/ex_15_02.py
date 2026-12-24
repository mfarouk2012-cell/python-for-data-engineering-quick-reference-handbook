from hour import audit, lab, summarize

with lab("fixed") as p:
    rows = p.rows()
    for i, delta in enumerate([10, -10]):
        m, t, w, r = rows[i]
        rows[i] = (m, t, w + delta, r)
    print(audit(rows), summarize(rows))
    print(rows == p.rows())
