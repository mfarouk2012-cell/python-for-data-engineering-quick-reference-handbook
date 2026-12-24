from hour import lab, record

with lab("first") as p:
    new = record(wh=200, rev=2)
    p.load("change", [new])
    sql = "SELECT wh, rev FROM latest "
    print(p.query(sql + "WHERE meter='A' "
                  "AND hour(stamp)=8"))
