from hour import lab, record

with lab("first") as p:
    try:
        p.load("bad", [record(wh=100)])
    except ValueError as e:
        print(str(e).split("(")[0].strip())
    print(p.totals())
