import json
from pathlib import Path
from collections import Counter

root = Path(__file__).parent
count = Counter()
for a, b in zip(
    *(
        map(json.loads, (root / f"{x}-all.txt").read_text().splitlines())
        for x in ["base", "tmle"]
    ),
    strict=True,
):
    assert a[:2] == b[:2]
    moved = []
    for w, (old, new) in enumerate(zip(a[2], b[2], strict=True)):
        if old is None:
            assert old == new
            count["refused"] += 1
            continue
        count["fits"] += 1
        for j, (i, k) in enumerate(zip(old, new, strict=True)):
            assert i >= k
            count["terms"] += 1
            count["shown BASE"] += int(i)
            if i != k:
                count["newly held"] += 1
                moved.append((w, j))
    print(a[0], len(moved), moved)
print(count)
