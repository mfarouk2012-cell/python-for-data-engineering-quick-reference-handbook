from hour import lab

with lab("first") as p:
    sql = "SELECT meter, hour(stamp) "
    sql += "FROM expected ANTI JOIN latest "
    sql += "USING (meter, stamp)"
    p.gaps()
    print(p.query(sql))
