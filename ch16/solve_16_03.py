from hour import lab, snapshot

with lab("fixed") as p:
    p.publish()
    rows = snapshot(p.active())
    for meter in "BA":
        values = [r[2] for r in rows if r[0] == meter]
        print(meter, len(values), sum(values))
