from hour import lab

with lab("fixed") as p:
    sql = "SELECT meter, hour(stamp) "
    sql += "FROM expected ANTI JOIN latest "
    sql += "USING (meter, stamp)"
    p.gaps()
    print(p.query(sql))
