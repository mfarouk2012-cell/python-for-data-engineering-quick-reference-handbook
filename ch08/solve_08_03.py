from hour import lab

with lab("fixed") as p:
    sql = "WITH labels(meter) AS (VALUES ('B')) "
    sql += "SELECT meter, count(*) FROM latest "
    sql += "ANTI JOIN labels USING (meter) "
    sql += "GROUP BY meter"
    print(p.query(sql))
