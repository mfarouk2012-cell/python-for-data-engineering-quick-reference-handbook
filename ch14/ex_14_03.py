from hour import DAY, NEXT, lab

with lab("both") as p:
    for day in (DAY, NEXT):
        rebuilt = p.rebuild(day)
        print(day, rebuilt == p.rows(day))
