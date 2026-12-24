from hour import lab, read

with lab("first") as p:
    change = read("fix.jsonl")
    change[0]["site"] = "007"
    try:
        p.load("fix", change)
    except ValueError as e:
        print(e)
    print(p.totals())
