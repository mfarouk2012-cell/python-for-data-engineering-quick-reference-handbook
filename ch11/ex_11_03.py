from hour import lab, read

with lab("first") as p:
    patch = read("fix.jsonl")
    try:
        p.load("fix", patch, "commit")
    except RuntimeError:
        print(p.load("fix", patch))
    print(p.totals())
