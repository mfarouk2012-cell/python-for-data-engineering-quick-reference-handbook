from hour import audit, lab, snapshot

with lab("first") as p:
    if any(audit(p.rows())):
        print("Hold", p.gaps())
    else:
        print("Release", len(snapshot(p.publish())))
