from hour import lab

with lab("first") as p:
    sql = "SELECT delivery, line_no FROM history "
    sql += "WHERE meter='A' AND hour(stamp)=8 "
    print(p.query(sql + "ORDER BY line_no"))
