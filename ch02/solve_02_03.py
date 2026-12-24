from hour import record
a = record()
b = record(wh=200, rev=2)
fields = ("meter", "stamp", "rev")
print(all(a[k] == b[k] for k in fields))
print(a["rev"], b["rev"])
