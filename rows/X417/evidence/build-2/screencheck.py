import json
from pathlib import Path
from collections import Counter

root = Path(__file__).parent
counts = Counter()
for a, b in zip(
    *(
        map(json.loads, (root / f"{x}-screen.txt").read_text().splitlines())
        for x in ["base", "tmle"]
    ),
    strict=True,
):
    assert a[:2] == b[:2]
    moved = []
    for w, (old, new) in enumerate(zip(a[2], b[2], strict=True)):
        if isinstance(old, str):
            assert old == new
            counts["refused"] += 1
            moved.append("refused")
            continue
        counts["fits"] += 1
        changed = []
        for j, (i, k) in enumerate(zip(old, new, strict=True)):
            assert i[2] == k[2]
            assert i[1] or not k[1]
            counts["terms"] += 1
            counts["shown BASE"] += i[1]
            if i[1] and not k[1]:
                counts["newly held"] += 1
                changed.append(j)
        moved.append(changed)
    print(a[0], *moved)
print(counts)
