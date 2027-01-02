import json
from pathlib import Path
from collections import Counter

root = Path(__file__).parent
counts = Counter()
for a, b in zip(
    *(
        map(json.loads, (root / f"{x}.txt").read_text().splitlines())
        for x in ["base", "tmle"]
    ),
    strict=True,
):
    assert a[:2] == b[:2]
    counts["pairs"] += 1
    counts["identical fits"] += a == b
    counts["warning changes"] += a[-1] != b[-1]
    for k, old in a[2].items():
        new = b[2][k]
        assert old[2] == new[2]
        assert old[1] or not new[1], (a[:2], k)
        if old[1] and not new[1]:
            print("new withholding", a[:2], k)
            counts["newly withheld"] += 1
        else:
            assert old == new
            counts["identical"] += 1
print(counts)
