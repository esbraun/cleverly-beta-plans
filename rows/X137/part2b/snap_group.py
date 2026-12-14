"""Group a peak_probe snapshot by its innermost K cleverly frames. Usage: snap_group.py SNAP N P [K]."""
import sys, tracemalloc
from collections import Counter
snap = tracemalloc.Snapshot.load(sys.argv[1])
n, p = int(sys.argv[2]), int(sys.argv[3])
k = int(sys.argv[4]) if len(sys.argv) > 4 else 2
vec = 8 * n
groups = Counter()
for stat in snap.statistics("traceback"):
    sites = [f"{f.filename.split('/cleverly/')[-1]}:{f.lineno}" for f in reversed(list(stat.traceback))
             if "/cleverly/" in f.filename and "site-packages" not in f.filename][:k]
    groups[" <- ".join(sites) or "other"] += stat.size
for site, size in groups.most_common(40):
    if size / vec >= 2:
        print(f"{size/vec:8.1f}  {site}")
