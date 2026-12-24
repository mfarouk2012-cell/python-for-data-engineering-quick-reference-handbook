from hour import read
r = read()[-1]
site = r["site"]
print(site, len(site))
print(type(r["wh"]).__name__)
