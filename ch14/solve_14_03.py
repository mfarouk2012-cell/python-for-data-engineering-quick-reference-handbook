from hour import DAY, NEXT, lab

with lab("both") as p:
    for day in (NEXT, DAY):
        rebuilt = p.rebuild(day)
        print(day, rebuilt == p.rows(day))
