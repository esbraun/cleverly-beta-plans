"""Rough power of S-i's plugin_control on the plan's interior law (IPW product-limit stand-in for LTMLE)."""
import numpy as np, sys
from scipy.special import expit, logit
from scipy import stats
rng = np.random.default_rng(54)
targets = np.array([0.04, 0.01, 0.005, 0.005])
# calibrate alpha_t so that the marginal hazard among always-followers ~ targets (W ~ N(0,1), A=1)
W = rng.standard_normal(400000)
alpha = []
for h in targets:
    a = logit(h)
    for _ in range(50):
        a += logit(h) - logit(expit(a + 0.4*W - 0.5).mean())
    alpha.append(a)
alpha = np.array(alpha)
def truth():
    S = np.ones_like(W)
    for t in range(4):
        S *= 1 - expit(alpha[t] + 0.4*W - 0.5)
    return 1 - S.mean()
psi0 = truth()
def draw(n):
    w = rng.standard_normal(n)
    g = expit(0.3*w)
    a0 = rng.random(n) < g; a1 = rng.random(n) < g
    follow1 = a0; follow2 = a0 & a1
    ev = np.zeros((n, 4), bool); alive = np.ones(n, bool)
    for t in range(4):
        A = a0 if t < 2 else a1
        h = expit(alpha[t] + 0.4*w - 0.5*A)
        e = alive & (rng.random(n) < h)
        ev[:, t] = e; alive &= ~e
    return w, g, follow1, follow2, ev
def est(n, R):
    out = []
    for _ in range(R):
        w, g, f1, f2, ev = draw(n)
        alive = np.ones(n, bool); S = 1.0; var_terms = []; fired = False; sup = []
        for t in range(4):
            fol = f1 if t < 2 else f2
            wt = 1/g if t < 2 else 1/g**2
            rows = alive & fol
            if rows.sum() == 0: break
            ww = wt[rows]; y = ev[rows, t].astype(float)
            h = np.sum(ww*y)/np.sum(ww)
            if y.sum() == 0 and t >= 2: fired = True
            v = np.sum(ww**2*(y-h)**2)/np.sum(ww)**2
            if y.sum() == 0:
                hu = 1 - 0.025**(1/rows.sum()); sup.append(hu*(1-hu)*np.sum(ww**2)/np.sum(ww)**2/max((1-h)**2,1e-12))
            var_terms.append(v/max((1-h)**2, 1e-12)); S *= 1-h
            alive &= ~ev[:, t]
        psi = 1 - S; se = S*np.sqrt(sum(var_terms))
        out.append((psi, se, fired, S*np.sqrt(sum(var_terms)+sum(sup))))
    return np.array(out, dtype=float)
n = int(sys.argv[1]); R = int(sys.argv[2])
o = est(n, R)
cov = np.abs(o[:,0]-psi0) <= 1.96*o[:,1]
f = o[:,2] == 1
k = cov[f].sum(); m = f.sum()
print(f"n={n} R={R} truth={psi0:.4f} firing share={f.mean():.3f} plug-in coverage on firing draws={k/m:.3f} (99% CP upper {stats.beta.ppf(0.995,k+1,m-k):.3f}) all draws={cov.mean():.3f}")
c2 = np.abs(o[:,0]-psi0) <= 1.96*o[:,3]
print(f"supplemented coverage firing={c2[f].mean():.3f} nonfiring plug-in={cov[~f].mean():.3f} all={c2.mean():.3f}")
print("bias/SD on firing draws", (o[f,0].mean()-psi0)/o[:,0].std())
