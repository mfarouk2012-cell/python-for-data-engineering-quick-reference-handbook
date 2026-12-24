from hour import read
for r in read("fix.jsonl"):
    print(r["meter"], r["wh"], r["rev"])
