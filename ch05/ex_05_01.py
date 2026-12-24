from hour import parse, record
r = record(wh="0")
meter, when, wh, rev = parse(r)
print(meter, when.hour, wh)
print(bool(wh), wh is None)
