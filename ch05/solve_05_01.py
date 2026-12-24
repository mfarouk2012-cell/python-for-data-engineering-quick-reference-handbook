from hour import parse, record
r = record(wh="1")
meter, when, wh, rev = parse(r)
print(meter, when.hour, wh)
print(bool(wh), wh is None)
