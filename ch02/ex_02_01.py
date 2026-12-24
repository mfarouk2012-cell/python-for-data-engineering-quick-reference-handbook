from hour import read
rows = read()
keys = {(r["meter"], r["stamp"]) for r in rows}
print(len(rows), len(keys))
