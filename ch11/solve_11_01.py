from hour import lab, read

with lab("fixed") as p:
    print(p.load("fix", read("fix.jsonl")))
    print(p.totals())
    print(p.query("SELECT count(*) FROM ledger"))
