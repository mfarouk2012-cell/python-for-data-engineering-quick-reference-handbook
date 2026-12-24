from hour import lab, snapshot

with lab("fixed") as p:
    try:
        p.publish(stop="after")
    except RuntimeError:
        print(p.active() is None)
    path = p.publish()
    print(path == p.publish(), len(snapshot(path)))
