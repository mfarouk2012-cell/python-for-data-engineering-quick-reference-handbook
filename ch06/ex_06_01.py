from hour import lab

with lab("first") as p:
    for table in ("history", "latest"):
        sql = "SELECT count(*) FROM " + table
        print(table, p.query(sql)[0][0])
