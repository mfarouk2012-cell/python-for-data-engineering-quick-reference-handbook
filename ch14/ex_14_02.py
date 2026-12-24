from hour import NEXT, lab, record

with lab("both") as p:
    other = p.publish(NEXT)
    p.load("r3", [record(wh=250, rev=3)])
    p.publish()
    print(p.active(NEXT) == other)
    print(p.rows() == p.rebuild())
