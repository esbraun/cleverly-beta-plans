"""Designed pass chances of the primary phase (R = 1,200) and the n = 2000 rungs (R = 1,000).

Resamples whole draws from the 16,000 static-2 stage-2 calibration draws of S and S0 (the
truth cell at n = 2000, the same cell the primary phase and the n = 2000 rung fit), and applies
the gate's legs: 99% Clopper-Pearson coverage lower end >= 0.90, the bias equivalence at 0.25
SD, and the SE-ratio leg (primary: 99% bootstrap interval within (0.8, 1.2); rung: point
estimate within (0.8, 1.2)).
"""
import numpy as np
from pathlib import Path
from scipy.stats import beta, norm
from tests.studies import mediation_static_pilot as p, mediation_static as study, _mediation_static_law as law

raw = p.read_raw([Path('/home/user/x5-pilot/calibration')]).values()
rng = np.random.default_rng(7)
def cp_low(k, n, cl=0.99):
    a = (1 - cl) / 2
    return np.where(k == 0, 0.0, beta.ppf(a, k, n - k + 1))
out = {}
for name in ("S", "S0"):
    recs = [r for r in raw if r['law'] == name and r['replicate'] < 16000]
    labs = list(recs[0]['fits']['truth']['readings'])
    tr = study.truths(name)
    E, SE = [], []
    for lab in labs:
        est = np.array([r['fits']['truth']['readings'][lab][0] for r in recs])
        se = np.array([r['fits']['truth']['readings'][lab][1] for r in recs])
        t = tr[lab]
        if lab in law.RATIOS:
            est, t = np.log(est), np.log(t)
        E.append(est - t); SE.append(se)
    out[name] = (labs, np.array(E), np.array(SE))
    print(name, len(recs), labs)
z = norm.ppf(0.975)
def sims(R, B=20000):
    res = {}
    for name, (labs, E, SE) in out.items():
        N = E.shape[1]
        idx = rng.integers(0, N, size=(B, R))
        cov = (np.abs(E[:, idx]) <= z * SE[:, idx]).sum(axis=2)  # labs x B
        low = cp_low(cov, R)
        e = E[:, idx]; sd = e.std(axis=2, ddof=1); bias = e.mean(axis=2)
        # bias equivalence: 99% CI of bias inside +-0.25 sd
        hw = norm.ppf(0.995) * sd / np.sqrt(R)
        beq = (np.abs(bias) + hw) <= 0.25 * sd
        ratio = SE[:, idx].mean(axis=2) / sd
        res[name] = (labs, low >= 0.90, beq, ratio)
    return res
for R, title in ((1200, "primary"), (1000, "rung n=2000")):
    res = sims(R)
    allpass = None
    for name, (labs, cov_ok, beq, ratio) in res.items():
        for i, lab in enumerate(labs):
            print(f"{title} {name} {lab:8s} P(cov)={cov_ok[i].mean():.4f} P(bias)={beq[i].mean():.4f} ratio q0.5%={np.quantile(ratio[i],0.005):.3f} q99.5%={np.quantile(ratio[i],0.995):.3f}")
        ok = (cov_ok & beq).all(axis=0)
        print(f"{title} {name} all rows P={ok.mean():.4f}")
    if R == 1000:
        labs, cov_ok, beq, ratio = res["S"]
        sel = [labs.index(x) for x in ("ide", "iie", "ite")]
        print("rung n=2000 S ide,iie,ite joint P=%.4f" % (cov_ok[sel] & beq[sel]).all(axis=0).mean())
# The primary phase gates the identity-scale rows only (performance-tests.csv of the smoke).
res = sims(1200)
labs, cov_ok, beq, ratio = res["S"]
sel = [labs.index(x) for x in ("theta11", "theta10", "theta00", "ide", "iie", "ite")]
print("primary S identity rows joint P=%.4f" % (cov_ok[sel] & beq[sel]).all(axis=0).mean())
print("primary S theta10 red and iie green P=%.4f" % ((~cov_ok[labs.index("theta10")]) & cov_ok[labs.index("iie")]).mean())
