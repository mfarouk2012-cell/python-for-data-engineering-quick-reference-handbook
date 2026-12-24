from hour import lab, snapshot

with lab("fixed") as p:
    a = p.stage()
    b = p.stage()
    print(a == b)
    print(snapshot(a) == snapshot(b))
