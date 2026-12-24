from hour import read
r = read()[0]
site = r["site"]
print(site, len(site))
print(type(r["wh"]).__name__)
