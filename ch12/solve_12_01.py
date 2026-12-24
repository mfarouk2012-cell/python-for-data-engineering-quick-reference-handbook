from hour import lab

with lab("first") as p:
    try:
        path = p.stage()
        print(path.name, path.exists())
    except ValueError as error:
        print(error)
    print(p.active())
