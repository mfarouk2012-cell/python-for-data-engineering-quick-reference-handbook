from hour import lab, read

with lab("fixed") as p:
    with lab() as other:
        other.load("fix", read("fix.jsonl"))
        print(other.totals())
        print(other.rows() == p.rows())
