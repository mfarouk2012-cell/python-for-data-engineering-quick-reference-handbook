from hour import lab, read

with lab("first") as p:
    late, newer = read("fix.jsonl")
    p.load("late", [late])
    before = p.totals()[1]
    p.load("edit", [dict(newer, wh=80)])
    after = p.totals()[1]
    print(before, after, after - before)
