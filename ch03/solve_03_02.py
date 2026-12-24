from hour import read
for r in reversed(read("fix.jsonl")):
    print(r["meter"], r["wh"], r["rev"])
