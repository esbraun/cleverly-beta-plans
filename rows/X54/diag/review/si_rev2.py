"""Stand-in for the rev 2 S-i law (IPW product-limit with Greenwood-type plug-in, not LTMLE).
Treatment before nodes 1, 3, 4 with always-follow probabilities 0.5, 0.5, 0.25; hazards
expit(a_t + 0.4W - 0.5A) calibrated to marginal (0.03, 0.03, 0.05, 0.07) under always."""
import numpy as np, sys
from scipy.special import expit, logit
from scipy import stats
rng = np.random.default_rng(542)
targets = np.array([0.03, 0.03, 0.05, 0.07]); follow = (0.5, 0.5, 0.25); tb = (0, 2, 3)
W = rng.standard_normal(400000); alpha = []
for h in targets:
    a = logit(h)
    for _ in range(50): a += logit(h) - logit(expit(a + 0.4*W - 0.5).mean())
    alpha.append(a)
alpha = np.array(alpha)
S = np.ones_like(W)
for t in range(4): S *= 1 - expit(alpha[t] + 0.4*W - 0.5)
psi0 = 1 - S.mean()
def one(n):
    w = rng.standard_normal(n)
    A = [rng.random(n) < p for p in follow]
    fol = np.ones(n, bool); pc = 1.0; alive = np.ones(n, bool); Sh = 1.0; v = []; sup = []; fired4 = False; k = 0
    for t in range(4):
        if t in tb: fol = fol & A[k]; pc *= follow[k]; k += 1
        h_true = expit(alpha[t] + 0.4*w - 0.5)
        ev = alive & fol & (rng.random(n) < h_true)
        rows = alive & fol
        m = rows.sum()
        if m == 0: return None
        y = ev[rows].astype(float); h = y.mean()
        var = h*(1-h)/m
        if y.sum() == 0:
            hu = 1 - 0.025**(1/m); sup.append(hu*(1-hu)/m)
            if t == 3: fired4 = True
        v.append(var/max((1-h)**2, 1e-12)); Sh *= 1 - h
        alive &= ~ev
        # rows that had the event leave; non-followers ignored
    se = Sh*np.sqrt(sum(v)); se2 = Sh*np.sqrt(sum(v) + sum(s/(1-0)**2 for s in sup))
    return 1 - Sh, se, se2, fired4
n, R = int(sys.argv[1]), int(sys.argv[2])
o = [one(n) for _ in range(R)]; o = np.array([x for x in o if x is not None], float)
p = np.abs(o[:,0]-psi0) <= 1.96*o[:,1]; s = np.abs(o[:,0]-psi0) <= 1.96*o[:,2]; f = o[:,3] == 1
print(f"n={n} kept={len(o)} truth={psi0:.4f} node-4 firing share={f.mean():.3f}")
print(f"  plug-in: firing {p[f].mean():.3f} non-firing {p[~f].mean():.3f} all {p.mean():.3f}")
print(f"  supplemented: firing {s[f].mean():.3f} non-firing {s[~f].mean():.3f} all {s.mean():.3f}")
print(f"  median supplemented/plug-in SE on firing draws {np.median(o[f,2]/o[f,1]):.2f}")
