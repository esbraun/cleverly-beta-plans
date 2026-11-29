"""SD/eff, mean-SE/eff and RMS-SE/eff of the diag1 arms (and the 4,000-draw pilot), with bootstrap SDs.

python moments.py  (reads the diag1 jsonl outputs and the calibration pilot raw file)
RMS SE is the right check of the variance estimator: E[sigma_hat^2] is unbiased for Var(D_hat),
while mean SE is pulled down by Jensen when sigma_hat^2 is skewed.
"""
import json, sys
import numpy as np
from tests.studies import mediation_static as study
SP = "/tmp/claude-0/-home-user/4a7edf3f-3d3c-5cc4-85ed-186e0aa72b03/scratchpad"
LABS = ("theta10", "ide", "iie", "ite", "theta11", "theta00", "nie", "nte", "nde")

def table(name, n, arm, e, s, rng):
    key = f"{name}_{lab}"
    eff = study.efficient_sd(key, n)
    def stats(i):
        sd = e[i].std(ddof=1)
        return sd / eff, s[i].mean() / eff, np.sqrt((s[i] ** 2).mean()) / eff, np.median(s[i]) / eff, s[i].mean() / sd
    point = stats(np.arange(len(e)))
    bs = np.array([stats(rng.integers(0, len(e), len(e))) for _ in range(400)])
    return point, bs.std(axis=0)

rng = np.random.default_rng(7)
rows = []
for n in (2000, 8000, 32000):
    recs = [json.loads(l) for l in open(f"{SP}/diag/n{n}.jsonl") if l.strip()]
    for name in ("S", "Sv", "S0"):
        mine = [r for r in recs if r["law"] == name]
        for arm in ("study", "oracle"):
            keep = [r for r in mine if "readings" in r["arms"].get(arm, {})]
            if not keep: continue
            for lab in LABS:
                if lab not in keep[0]["arms"][arm]["readings"]: continue
                e = np.array([r["arms"][arm]["readings"][lab][0] for r in keep]); s = np.array([r["arms"][arm]["readings"][lab][1] for r in keep])
                p, b = table(name, n, arm, e, s, rng)
                rows.append((name, lab, n, arm, len(e), p, b))
# the 4,000-draw calibration pilot, study arm, n = 2000
recs = [json.loads(l) for l in open(f"{SP}/x5cal/raw0/calpilot_0_of_1.jsonl") if l.strip()]
for name in ("S", "Sv", "S0", "S_cont"):
    mine = [r for r in recs if r.get("mode") == "calpilot" and r["law"] == name]
    for lab in LABS:
        if lab not in mine[0]["fits"]["truth"]["readings"]: continue
        e = np.array([r["fits"]["truth"]["readings"][lab][0] for r in mine]); s = np.array([r["fits"]["truth"]["readings"][lab][1] for r in mine])
        p, b = table(name, 2000, "pilot4000", e, s, rng)
        rows.append((name, lab, 2000, "pilot4000", len(e), p, b))
print("law lab n arm R | SD/eff  meanSE/eff  rmsSE/eff  medianSE/eff  SEratio (each ± bootstrap SD)")
for name, lab, n, arm, R, p, b in rows:
    print(f"{name:6s} {lab:7s} {n:6d} {arm:9s} {R:5d} | " + "  ".join(f"{x:.3f}±{y:.3f}" for x, y in zip(p, b)))
