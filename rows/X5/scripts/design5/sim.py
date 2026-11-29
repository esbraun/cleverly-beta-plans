import importlib.util, math, sys
import numpy as np
from scipy.stats import norm
spec = importlib.util.spec_from_file_location("sizing", "/home/user/x5wt/tests/studies/mediation_static_sizing.py")
sz = importlib.util.module_from_spec(spec); sys.modules["sizing"] = sz; spec.loader.exec_module(sz)
assert "cleverly" not in sys.modules
counts = {"S": 9, "Sv": 6, "S0": 6, "S_cont": 6}
law = np.repeat(np.arange(4), list(counts.values()))
rows = len(law); iie = 4  # S_iie
c = sz.C_PLAN; z = sz.bonferroni_z(rows); Z = sz.Z99
sd1, sd2 = math.sqrt(c/4000), math.sqrt(c/16000)
cs1, cs2 = math.sqrt(.95*.05/4000), math.sqrt(.95*.05/16000)
print("z", z, "cov zone", Z*cs1, z*cs1, "ratio zone", Z*sd1, z*sd1)
def err(rng, n, rho):
    # (ratio, coverage) errors: within-law corr 0.5, within-row cross corr rho
    def pair(shape):
        a = rng.normal(size=shape); b = rho*a + math.sqrt(1-rho**2)*rng.normal(size=shape)
        return a, b
    La, Lb = pair((n, 4)); ua, ub = pair((n, rows))
    s = math.sqrt(.5)
    return s*La[:, law] + s*ua, s*Lb[:, law] + s*ub
def passes(ratio, model_cov, rho, n=400_000, seed=1):
    rng = np.random.default_rng(seed)
    tr = np.ones(rows); tr[iie] = ratio
    tc = 2*norm.cdf(1.96*tr)-1 if model_cov else np.full(rows, .95)
    a1, b1 = err(rng, n, rho); a2, b2 = err(rng, n, rho)
    r1 = tr + sd1*a1; r2 = tr + (sd1*a1 + 3*math.sqrt(c/12000)*a2)/4
    if model_cov:
        q1 = tc + cs1*b1; q2 = tc + (cs1*b1 + 3*math.sqrt(.95*.05/12000)*b2)/4
    else:
        q1 = tc + 0*b1; q2 = tc + 0*b2
    d1 = (np.abs(r1-1) > z*sd1) | (np.abs(q1-.95) > z*cs1)
    zr = (np.abs(r1-1) > Z*sd1) & (np.abs(r1-1) <= z*sd1)
    zc = (np.abs(q1-.95) > Z*cs1) & (np.abs(q1-.95) <= z*cs1)
    zone = zr | zc
    lawf = np.zeros((n, 4), bool)
    for k in range(4): lawf[:, k] = zone[:, law == k].any(1)
    d2 = ((np.abs(r2-1) > z*sd2) | (np.abs(q2-.95) > z*cs2)) & lawf[:, law]
    ok = ~(d1.any(1) | d2.any(1))
    return ok.mean(), lawf.any(1).mean()
for label, mc, rho in (("coverage fixed (test model)", False, 0), ("coverage noisy, rho 0", True, 0.0), ("coverage noisy, rho 0.7", True, 0.7)):
    out = [passes(r, mc, rho) for r in (1.0, .97, .96, .95)]
    print(label, " ".join(f"{r}: pass {p:.3f} followup {f:.3f}" for r, (p, f) in zip((1.0, .97, .96, .95), out)))
for r in (.97, .96, .95): print(r, "true cov", 2*norm.cdf(1.96*r)-1, "off", .95-(2*norm.cdf(1.96*r)-1))
print("--- old rule (no coverage zone), noisy coverage")
_orig = passes
def passes_old(ratio, rho, n=400_000, seed=1):
    rng = np.random.default_rng(seed)
    tr = np.ones(rows); tr[iie] = ratio; tc = 2*norm.cdf(1.96*tr)-1
    a1, b1 = err(rng, n, rho); a2, b2 = err(rng, n, rho)
    r1 = tr + sd1*a1; r2 = tr + (sd1*a1 + 3*math.sqrt(c/12000)*a2)/4
    q1 = tc + cs1*b1; q2 = tc + (cs1*b1 + 3*math.sqrt(.95*.05/12000)*b2)/4
    d1 = (np.abs(r1-1) > z*sd1) | (np.abs(q1-.95) > z*cs1)
    zone = (np.abs(r1-1) > Z*sd1) & (np.abs(r1-1) <= z*sd1)
    lawf = np.zeros((n, 4), bool)
    for k in range(4): lawf[:, k] = zone[:, law == k].any(1)
    d2 = ((np.abs(r2-1) > z*sd2) | (np.abs(q2-.95) > z*cs2)) & lawf[:, law]
    return (~(d1.any(1) | d2.any(1))).mean()
for rho in (0.0, 0.7):
    print(rho, [round(passes_old(r, rho), 3) for r in (1.0, .97, .96, .95)])
