from hour import lab, read

with lab("first") as p:
    fix = read("fix.jsonl")
    p.load("late", fix[:1])
    print(p.gaps(), p.totals())
