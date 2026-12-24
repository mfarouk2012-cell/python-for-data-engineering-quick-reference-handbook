from hour import NEXT, lab

with lab("fixed") as p:
    print(p.totals())
    print(p.totals(NEXT))
