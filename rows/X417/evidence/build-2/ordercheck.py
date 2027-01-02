from pathlib import Path

root = Path(__file__).parent
(a, x), (b, y) = [
    (root / f"{k}-orders.txt").read_text().splitlines() for k in ("base", "tmle")
]
assert a == b
i, j = int(x, 16), int(y, 16)
print(
    len(x) * 4,
    "decisions",
    (i & ~j).bit_count(),
    "lost",
    (j & ~i).bit_count(),
    "added",
    a,
)
assert i & ~j == 0
