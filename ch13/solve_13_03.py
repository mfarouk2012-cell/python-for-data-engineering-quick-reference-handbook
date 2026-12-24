from hour import lab, record, snapshot

with lab("fixed") as p:
    old = p.publish()
    p.load("r3", [record(wh=175, rev=3)])
    new = p.publish()
    for path in (old, new):
        print(snapshot(path)[8][2])
