from hour import reason, record
r = record()
print(reason(dict(r, unit="kWh")))
r["stamp"] = "2026-04-01T08:30:00Z"
print(reason(r))
