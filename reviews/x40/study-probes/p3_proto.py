import sys, numpy as np
from tests.studies import mtp_boundaries_common as c
alpha, x1, w = map(float, sys.argv[1:4])
def lc(z): return np.logaddexp(z, -z) - np.log(2.0)
def D(x): return x - alpha*w*(lc((x - x1)/w) - lc(x1/w))
def Dp(x): return 1.0 - alpha*np.tanh((x - x1)/w)
def Dinv(y):
    x = np.array(y, dtype=float, copy=True)
    for _ in range(60):
        x = x - (D(x) - y)/Dp(x)
    return x
def fwd(a, u):
    u = np.asarray(u, float); return u - D(u - np.asarray(a, float))
def inv(b, u):
    u = np.asarray(u, float); return u - Dinv(u - np.asarray(b, float))
def slope(b, u):
    u = np.asarray(u, float); return 1.0/Dp(Dinv(u - np.asarray(b, float)))
c._power = fwd; c.power_inverse = inv; c.power_slope = slope
c.MAPS["p3"] = (fwd, fwd)
c.truth.cache_clear() if hasattr(c.truth, "cache_clear") else None
f = c.bound_sample("B")
d = c.eif("p3", "B", f) - c.eif("natural", "B", f)
s = np.sort(d**2)[::-1]
print("sd %.3f max %.1f kurt %.1f top10 %.3f" % (d.std(), np.abs(d).max(), np.mean((d-d.mean())**4)/d.var()**2, s[:10].sum()/s.sum()))
for k in (20000, 50000, 100000): print(" sd at", k, round(float((c.eif("p3","B",f.iloc[:k]) - c.eif("natural","B",f.iloc[:k])).std()),3))
u = c.upper(f["W2"].to_numpy()); a = f["A1"].to_numpy()
b = fwd(a, u); print(" slope at the policy image q01..q99", np.round(np.quantile(slope(b, u), [.01,.1,.5,.9,.99]),2), "disp q", np.round(np.quantile(b-a,[.01,.5,.99]),2))
print(" contrast", c.contrast("p3") if hasattr(c,"contrast") else None)
