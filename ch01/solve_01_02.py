from hour import read
rows = read()
values = [int(r["wh"]) for r in rows]
print(sum(values[:-1]))
