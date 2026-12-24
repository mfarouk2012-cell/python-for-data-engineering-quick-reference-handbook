from hour import grid, NEXT
today = grid()
tomorrow = grid(NEXT)
print(len(today))
print(today[23][1].isoformat())
print(set(today).isdisjoint(tomorrow))
