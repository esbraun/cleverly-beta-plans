"""Read the paired X369 rev 3 challenge records without changing that row."""
from pathlib import Path
root = Path(__file__).resolve().parents[2] / "X369/evidence-review/rev3"
def rows(tag):
    return [s.split() for s in (root / f"mixed-{tag}.txt").read_text().splitlines()]
pairs = list(zip(rows("main"), rows("patch"), strict=True))
assert all(m[:4] == p[:4] for m,p in pairs)
for full in ("True", "False"):
    shown = [(m,p) for m,p in pairs if m[1]==full and "plugin" not in m[4]]
    lost = [(m,p) for m,p in shown if "plugin" in p[4]]
    saved = [(m,p) for m,p in lost if float(m[3]) <= 1e-10]
    print(full, "shown lost saved", len(shown), len(lost), len(saved),
          "max", max(float(m[3]) for m,p in lost),
          "same fixed-only SE and vector", sum(len(p)>6 and p[6]=="True" and p[5]==m[4] for m,p in saved))
