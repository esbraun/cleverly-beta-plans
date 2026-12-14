"""X158-F6 part B: read the node-Kish floor from A1's one-step plus pilot 2's paired w0 gap.

w0 (the weighted TMLE with the initial-Q residual) tracks the one-step within a paired MCSE on
every pilot-2 pair, and pilot 2's seeds read low, so absolute levels come from A1 (4,000
replicates per gated cell, same laws and fitted density): for each floor F and pair,
  A1 one-step coverage among fits with node Kish >= F   (A1 results, R up to 4,000)
  + pilot 2's paired w0 - one-step gap among its fits with node Kish >= F (R = 400)
and its MCSE (the two added in quadrature). Reads ../../../studies/a1/results/<cell>/*.jsonl and
../pilots/p02/<cell>.*.jsonl.  python floor.py
"""
import glob
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
A1 = os.path.join(HERE, "..", "..", "..", "studies", "a1", "results")
P2 = os.path.join(HERE, "..", "pilots", "p02")
Z = 1.959964
FLOORS = (30, 35, 40, 45, 50, 55, 60, 65, 70, 80, 90, 100)
MIN_FITS = 100  # a pair with fewer supported A1 fits at F is not read at that F


def load(pattern):
    out = {}
    for f in sorted(glob.glob(pattern)):
        for line in open(f):
            r = json.loads(line)
            for p in r.get("rows", []):  # a refused replicate has no rows
                out.setdefault((r["cell"], p["h"], p["a0"]), []).append(p)
    return out


def cover(T, psi, se):
    return (np.abs(np.asarray(psi) - T) <= Z * np.asarray(se)).astype(float)


a1, p2 = {}, {}
for cell in sorted(os.listdir(A1)):
    if os.path.isdir(os.path.join(A1, cell)) and cell != "contrast-pilot":
        a1.update(load(os.path.join(A1, cell, "chunk_*.jsonl")))
p2.update(load(os.path.join(P2, "*.jsonl")))

print("pair | F: A1 one-step cov | supported (fits) + pilot-2 w0-os gap = estimated w0 cov (MCSE)")
worst = {}
lines = []
for key in sorted(a1):
    rows = a1[key]
    if key not in p2 or "node_kish" not in rows[0]:
        continue
    k1 = np.array([p["node_kish"] for p in rows])
    c1 = cover(rows[0]["T"], [p["os"] for p in rows], [p["os_se"] for p in rows])
    q = p2[key]
    k2 = np.array([p["node_kish"] for p in q])
    d2 = cover(q[0]["T"], [p["w"] for p in q], [p["w_se_init"] for p in q]) - \
        cover(q[0]["T"], [p["os"] for p in q], [p["os_se"] for p in q])
    parts = []
    for F in FLOORS:
        m1, m2 = k1 >= F, k2 >= F
        if m1.sum() < MIN_FITS or m2.sum() < 25:
            parts.append(f"{F}: -")
            continue
        est = c1[m1].mean() + d2[m2].mean()
        se = np.sqrt(c1[m1].var(ddof=1) / m1.sum() + d2[m2].var(ddof=1) / m2.sum())
        parts.append(f"{F}: {est:.3f}({se:.3f},{m1.sum()})")
        if F not in worst or est + se < worst[F][1] + worst[F][2]:
            worst[F] = (key, est, se)
    lines.append(f"{key} median node Kish {np.median(k1):.0f} | " + "  ".join(parts))
print("\n".join(lines))
print("\nworst pair per floor (estimate + 1 MCSE, rule: >= 0.93)")
for F in FLOORS:
    key, est, se = worst[F]
    print(f"  F = {F:3d}: {key} {est:.3f} ({se:.3f}) -> {'pass' if est + se >= 0.93 else 'FAIL'}")

# Pairs pilot 2 did not run (twin, contrast/dial doses it skipped): one-step coverage alone. w0
# tracks the one-step within its paired MCSE on every pilot-2 pair, so this is the w0 reading
# up to that gap.
print("\nA1 pairs without a pilot-2 counterpart: one-step coverage | supported (fits)")
for key in sorted(a1):
    rows = a1[key]
    if key in p2 or "node_kish" not in rows[0]:
        continue
    k1 = np.array([p["node_kish"] for p in rows])
    c1 = cover(rows[0]["T"], [p["os"] for p in rows], [p["os_se"] for p in rows])
    parts = []
    for F in FLOORS:
        m1 = k1 >= F
        if m1.sum() < MIN_FITS:
            parts.append(f"{F}: -")
            continue
        est, se = c1[m1].mean(), c1[m1].std(ddof=1) / np.sqrt(m1.sum())
        parts.append(f"{F}: {est:.3f}({se:.3f},{m1.sum()})" + ("*" if est + se < 0.93 else ""))
    print(f"{key} median node Kish {np.median(k1):.0f} | " + "  ".join(parts))
