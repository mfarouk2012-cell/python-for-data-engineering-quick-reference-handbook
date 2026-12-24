from hour import lab, record, snapshot

with lab("fixed") as p:
    old = p.publish()
    p.load("r3", [record(wh=250, rev=3)])
    try:
        p.publish(stop="switch")
    except RuntimeError:
        print(p.active() == old)
    print(p.totals())
