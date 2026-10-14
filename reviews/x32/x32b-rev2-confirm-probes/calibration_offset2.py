"""Calibration rule feasibility (IPSI arms C1, C3, C6, same model as calibration_pilot.py) when
one arm's true SE ratio sits inside the band but off 1: C6 at 0.96, 0.97, 0.98, others at 1."""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b-confirm/scripts")
import contextlib, io
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    src = open("/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b-confirm/scripts/calibration_pilot.py").read().split("\nfor name, arms in")[0]
    ns = {"__file__": "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b-confirm/scripts/calibration_pilot.py"}
    exec(src, ns)
P, R, GRID = ns["P"], ns["R"], ns["GRID"]
def run(arms, offsets, r0=4000, sims=400, seed=5):
    rng = np.random.default_rng(seed)
    sr = 1 / (2 * (r0 - 1))
    chols = [np.linalg.cholesky(c ** 2 + 1e-12 * np.eye(len(c))) for c in arms]
    need = []
    for _ in range(sims):
        groups = [P.PilotGroup(o + np.sqrt(sr) * ch @ rng.standard_normal(len(c)), sr * c ** 2) for o, ch, c in zip(offsets, chols, arms)]
        tau = P.heterogeneity_bound(groups)
        hit = np.inf
        for r in GRID:
            if P.calibration_family_pass_probability(r, groups, tau) >= R.SIZED_PASS:
                hit = r; break
        need.append(hit)
    need = np.array(need)
    return np.mean(np.isinf(need)), np.median(need)
for r0, c6 in ((8000, 0.98), (8000, 0.97), (4000, 0.99)):
    p, med = run(ns["IPSI_ARMS"], (1.0, 1.0, c6), r0=r0, sims=300)
    print(f"IPSI, C6 true ratio {c6}, others 1, pilot {r0}: P(R > 50,000) = {p:.3f}; median R {med}", flush=True)
