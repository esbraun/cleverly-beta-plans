"""Summarize arms.py output against the calibration pilot's study arm on the same draws."""
import sys, json
import numpy as np
from pathlib import Path
from tests.studies import mediation_static_pilot as pilot, mediation_static as study
from tests.studies import _mediation_static_law as law
path, n = sys.argv[1], int(sys.argv[2])
recs = [json.loads(l) for l in open(path) if l.strip()]
cal = {}
if n == law.N:
    for r in pilot.read_raw([Path("/tmp/claude-0/-home-user/4a7edf3f-3d3c-5cc4-85ed-186e0aa72b03/scratchpad/x5cal/raw0")]).values():
        if r["mode"] == "calpilot":
            cal[(r["law"], r["replicate"])] = r["fits"]["truth"]
for name in ("S", "S0", "Sv"):
    mine = [r for r in recs if r["law"] == name and r["n"] == n]
    if not mine: continue
    for r in mine:
        if n == law.N: r["arms"]["study"] = cal[(name, r["replicate"])]
    arms = [a for a in ["study", "oracle", "glm", "flex", "glm_flex"] if a in mine[0]["arms"]]
    keep = [r for r in mine if all("readings" in r["arms"].get(a, {}) for a in arms)]
    tr = study.truths(name)
    print(f"{name} n={n} draws={len(keep)}")
    labels = [l for l in keep[0]["arms"]["study"]["readings"] if l not in law.RATIOS]
    for lab in labels:
        cells = []
        for a in arms:
            e = np.array([r["arms"][a]["readings"][lab][0] for r in keep]); s = np.array([r["arms"][a]["readings"][lab][1] for r in keep])
            sd = e.std(ddof=1); ratio = s.mean() / sd
            # bootstrap SD of the ratio
            rng = np.random.default_rng(1); bs = []
            for _ in range(300):
                i = rng.integers(0, len(e), len(e)); bs.append(s[i].mean() / e[i].std(ddof=1))
            cov = np.mean(np.abs(e - tr[lab]) <= 1.96 * s)
            key = f"{name}_{lab}"
            eff = sd / study.efficient_sd(key, n) if key in study.EFFICIENCY_BOUNDS else float("nan")
            cells.append(f"{a} {ratio:.3f}±{np.std(bs):.3f} sd/eff {eff:.3f} cov {cov:.3f}")
        print(f"  {lab:8s} " + " | ".join(cells))
