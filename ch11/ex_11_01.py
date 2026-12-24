from hour import lab, read

with lab("first") as p:
    print(p.load("fix", read("fix.jsonl")))
    print(p.totals())
    print(p.query("SELECT count(*) FROM ledger"))
