from hour import lab

with lab("fixed") as p:
    sql = "WITH labels(meter) AS "
    sql += "(VALUES ('A'),('A'),('B')) "
    sql += "SELECT count(*), sum(wh) FROM latest "
    sql += "JOIN labels USING (meter)"
    print(p.query(sql))
