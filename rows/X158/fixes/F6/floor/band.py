"""X158-F6 part B, review 2's band rule: one-step coverage by node-Kish band, per law (A1 cell).

For a floor F, every band at or above F in every cell must reach 0.93 within one MCSE, and a
band whose MCSE exceeds 0.01 reads "inconclusive", which blocks (never passes) at that F. Bands
pool all of a cell's (h, a0) pairs, so a pair cannot leave the reading by thinning out: its fits
stay in their band. Also prints one-sided miss rates (estimate below / above the interval).
Reads ../../../studies/a1/results/<cell>/*.jsonl (one-step; w0 tracks it within the paired
MCSE on every pilot-2 pair, floor.py).  python band.py
"""
import glob
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A1 = os.path.join(HERE, "..", "..", "..", "studies", "a1", "results")
Z = 1.959964
EDGES = (30, 45, 60, 80, 120, 200, np.inf)
FLOORS = (30, 45, 60, 80, 120)
MAX_MCSE = 0.01

data = {}
for cell in sorted(os.listdir(A1)):
    if not os.path.isdir(os.path.join(A1, cell)) or cell in ("contrast-pilot", "smoke"):
        continue
    for f in sorted(glob.glob(os.path.join(A1, cell, "chunk_*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            for p in r.get("rows", []):  # a refused replicate has no rows
                if "node_kish" in p:
                    t = (p["os"] - p["T"]) / p["os_se"]
                    data.setdefault(cell, []).append((p["node_kish"], t))

verdict = {F: [] for F in FLOORS}
print("cell | band: fits, coverage (MCSE), miss below / above")
for cell, rows in data.items():
    k = np.array([a for a, _ in rows])
    t = np.array([b for _, b in rows])
    parts = []
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        m = (k >= lo) & (k < hi)
        if m.sum() == 0:
            continue
        c = (np.abs(t[m]) <= Z).astype(float)
        est, se = c.mean(), c.std(ddof=1) / np.sqrt(m.sum()) if m.sum() > 1 else np.inf
        lo_m, hi_m = (t[m] < -Z).mean(), (t[m] > Z).mean()
        hi_s = "inf" if hi == np.inf else int(hi)
        parts.append(f"[{lo},{hi_s}) {m.sum()} {est:.3f}({se:.3f}) {lo_m:.3f}/{hi_m:.3f}")
        for F in FLOORS:
            if lo >= F:
                if se > MAX_MCSE:
                    verdict[F].append((cell, lo, est, se, "inconclusive"))
                elif est + se < 0.93:
                    verdict[F].append((cell, lo, est, se, "fails"))
    print(f"{cell}: " + " | ".join(parts))

print(f"\nfloor rule (every band >= F reaches 0.93 within 1 MCSE; MCSE > {MAX_MCSE} blocks)")
for F in FLOORS:
    bad = verdict[F]
    print(f"  F = {F}: " + ("passes" if not bad else "blocked by " + "; ".join(
        f"{c} [{lo},..) {e:.3f} ({s:.3f}) {why}" for c, lo, e, s, why in bad)))
