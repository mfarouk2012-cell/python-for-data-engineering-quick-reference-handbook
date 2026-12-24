from hour import lab, read

with lab("empty") as p:
    print(p.load("patch", read("fix.jsonl")))
    print(p.query("SELECT delivery FROM ledger"))
    print(p.totals())
