from hour import header, read
r = read()[0]
other = dict(reversed(list(r.items())))
other = r
header(other)
print(next(iter(other)), other["wh"])
