from hour import lab, read

with lab("first") as p:
    try:
        p.load("fix", read("fix.jsonl"), "commit")
    except RuntimeError as error:
        print(error)
    print(p.totals())
    print(p.query("SELECT count(*) FROM ledger"))
