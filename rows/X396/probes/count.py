from collections import Counter
from pathlib import Path

root = Path(__file__).parent
for name in ("baseline", "ordinary"):
    counts = {}
    for row in (root / (name + ".txt")).read_text().splitlines():
        if name == "ordinary":
            if not row.startswith("fit "):
                continue
            _, i, k, psi, low, high, label, scale, show, added, warn = row.split()
            flags = {"split_added": int(added) > 0, scale: 1}
        else:
            i, k, label, psi, low, high, t, total, added, show, first, warn = (
                row.split()
            )
            flags = {
                "first_added": float(added) > 0,
                "first_hit": first == "True",
                "hit": float(low) <= float(t) <= float(high),
                "added": float(total) > 0,
            }
        counts.setdefault(k, Counter()).update(dict(flags, n=1, shown=show == "True"))
        counts[k].update([label, warn])
    for k, v in counts.items():
        print(name, k, dict(v))
