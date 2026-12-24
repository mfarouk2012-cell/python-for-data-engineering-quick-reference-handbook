from hour import lab

with lab("fixed") as p:
    sql = "WITH labels(m) AS "
    sql += "(VALUES ('A'),('A'),('B')) "
    sql += "SELECT m, count(*) FROM labels "
    sql += "GROUP BY m HAVING count(*) > 1"
    print(p.query(sql))
