from hour import header, read
r = read()[0]
other = dict(reversed(list(r.items())))
header(other)
print(next(iter(other)), other["wh"])
