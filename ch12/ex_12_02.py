from hour import lab

with lab("fixed") as p:
    path = p.stage()
    rel = p.db.read_parquet(str(path))
    print(rel.columns)
    print(str(rel.types[2]))
