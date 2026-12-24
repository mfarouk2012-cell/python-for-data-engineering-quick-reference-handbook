from hour import read
rows = read()
keys = {(r["stamp"],) for r in rows}
print(len(rows), len(keys))
