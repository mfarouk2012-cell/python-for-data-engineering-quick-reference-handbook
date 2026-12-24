from hour import lab, read

with lab("first") as p:
    rows = read()
    rows[1]["wh"] = "110"
    try:
        print(p.load("first", rows))
    except ValueError as e:
        print(e)
    print(p.totals())
