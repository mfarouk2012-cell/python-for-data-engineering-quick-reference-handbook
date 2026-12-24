from hour import grid, NEXT
today = grid()
tomorrow = grid(NEXT)
print(len(today))
print(tomorrow[0][1].isoformat())
print(set(today).isdisjoint(tomorrow))
