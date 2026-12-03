"""Summarize X139 5.2 runs: worst paired time ratio, traced peaks, hazards agreement.

    python summarize.py <runs dir>
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

runs = Path(sys.argv[1])
cells: dict[tuple, dict] = defaultdict(lambda: defaultdict(dict))
for f in sorted(runs.glob("*.json")):
    m = re.match(r"(K\w+)_(\d+)_(\d+)_j(\d+)_(base|cand)_(\w+)\.json", f.name)
    if not m:
        continue
    cell, n, q, jobs, arm, tag = m.groups()
    d = json.loads(f.read_text())
    cells[(cell, int(n), int(q))][(arm, int(jobs))][tag] = (d, f)


def stage(d: dict) -> float | None:
    if "censored_at_seconds" in d:
        return None
    st = d["stages"]
    return st.get("fit", st.get("nuisance"))


for key, arms in cells.items():
    print(f"{key[0]} n={key[1]} q={key[2]}")
    for (arm, jobs), tags in sorted(arms.items()):
        times = [stage(d) for t, (d, _) in tags.items() if t != "trace"]
        shown = ", ".join("censored" if x is None else f"{x:.3f}" for x in times)
        peak = tags.get("trace", (None,))[0]
        traced = (
            f" fit traced peak {peak['fit_traced_peak'] / 2**20:.0f} MiB"
            if peak and peak.get("fit_traced_peak") is not None
            else ""
        )
        rss = max((d.get("maxrss_kib", 0) for d, _ in tags.values()), default=0) / 1024
        print(f"  {arm} jobs={jobs}: s [{shown}]{traced} max RSS {rss:.0f} MiB")
    base = arms.get(("base", 1), {})
    cand = arms.get(("cand", 1), {})
    pairs = [(stage(base[t][0]), stage(cand[t][0])) for t in base if t in cand and t != "trace"]
    ratios = [b / c for b, c in pairs if b is not None and c]
    if ratios:
        print(f"  paired base/cand ratios {[round(r, 1) for r in ratios]}; worst {min(ratios):.1f}x")
    if base and cand:
        diffs = []
        for t in base:
            if t in cand:
                a = np.load(base[t][1].with_suffix(".npy"))
                b = np.load(cand[t][1].with_suffix(".npy"))
                if a.shape == b.shape and a.size > 1:
                    ok = np.isfinite(a)
                    diffs.append(float(np.max(np.abs(a[ok] - b[ok]) / np.maximum(np.abs(a[ok]), 1e-300))))
        if diffs:
            print(f"  hazards max relative difference {max(diffs):.2e}")
    j1, j4 = arms.get(("cand", 1), {}), arms.get(("cand", 4), {})
    if key[0] == "K5" and j1 and j4:
        r = [stage(j1[t][0]) / stage(j4[t][0]) for t in j1 if t in j4]
        print(f"  n_jobs 1 / 4 ratios {[round(x, 2) for x in r]}; worst {min(r):.2f}x")
