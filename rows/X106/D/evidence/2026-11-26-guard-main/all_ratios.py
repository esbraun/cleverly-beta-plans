"""predicted_bytes / peak for every row on current main code, per family and rev 9 grid file family.

Usage (PYTHONPATH = main src): all_ratios.py NEW.jsonl [NEW.jsonl ...]
Uses each row's recorded guard counts as current main computes them (all FitCounts fields)."""
import collections, json, sys

from cleverly.longitudinal import _memory_guard as G

table = collections.defaultdict(list)
low = []
for path in sys.argv[1:]:
    for r in map(json.loads, open(path)):
        if r.get("status") != "ok" or not r.get("counts"):
            continue
        c = dict(r["counts"]); c["horizons"] = tuple(c["horizons"])
        counts = G.FitCounts(**c)
        ratio = G.predicted_bytes(counts) / r["peak"]
        kind = "fitted-shape" if not (r.get("default") or r.get("boot") or r.get("repeats", 1) > 1
                                      or r.get("censor") or r.get("n_jobs", 1) > 1) else "check"
        table[(counts.family, kind)].append(ratio)
        if ratio < 1.32:
            low.append((round(ratio, 3), counts.family, r["n"], {k: r.get(k) for k in
                        ("est", "T", "R", "folds", "H", "J", "B", "default", "boot", "repeats", "censor", "n_jobs")}))
for (fam, kind), v in sorted(table.items()):
    v.sort()
    print(f"{fam:28} {kind:13} {len(v):>4} min {v[0]:.2f} median {v[len(v)//2]:.2f} max {v[-1]:.2f}")
print("rows below 1.32:")
for x in sorted(low, key=lambda t: t[0]):
    print(" ", x)
