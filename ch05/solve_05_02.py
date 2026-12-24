from hour import reason, record
rows = [record(wh=0), record(wh=None)]
for n, r in enumerate(rows, 1):
    print(n, reason(r))
