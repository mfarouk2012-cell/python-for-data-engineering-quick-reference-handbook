from hour import NEXT, lab

with lab("both") as p:
    print(p.totals())
    print(p.totals(NEXT))
