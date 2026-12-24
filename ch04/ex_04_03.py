from hour import lab, read

with lab("first") as p:
    change = read("fix.jsonl")
    del change[0]["unit"]
    try:
        p.load("fix", change)
    except ValueError as e:
        print(e)
    print(p.totals())
