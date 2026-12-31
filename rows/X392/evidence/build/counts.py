"""Audit the paired and smoke transcripts without drawing any data."""
import ast
from pathlib import Path
from collections import Counter

folder = Path(__file__).resolve().parent
counts = Counter()
for line in (folder / "tmle-paired_build.txt").read_text().splitlines():
    case, raw = line.split(" ", 1)
    if case == "seven":
        continue
    row = ast.literal_eval(raw)
    for k in row:
        if k.startswith("("):
            left, right = ast.literal_eval(k)
            assert left == right
    counts.update(row)
assert counts["label"] == 0
print(dict(counts))

def audit(tree):
    for line in (folder / f"{tree}-smoke.txt").read_text().splitlines():
        if "std_error" in line:
            key, data = line.split("[", 1)
            yield key.strip(), ast.literal_eval("[" + data)[0]

pairs = list(zip(audit("base"), audit("tmle"), strict=True))
assert len(pairs) == 7
for (key, old), (other, new) in pairs:
    assert key == other
    assert old["trigger"] == ("other" if key == "6 unequal_share 10 1 40" else "")
    assert new["trigger"] == ""
    if old["trigger"]:
        print(key, "stacked known W1", old, new)
