from hour import read
from collections import Counter
counts = Counter(r["meter"] for r in read())
for key in sorted(counts):
    print(key, counts[key] - 24)
