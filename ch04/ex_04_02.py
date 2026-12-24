from hour import read
for name in ("first.csv", "fix.jsonl"):
    r = read(name)[0]
    print(r.get("site", "unspecified"))
