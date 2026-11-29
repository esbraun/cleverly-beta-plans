import sys, itertools, numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, ipsi_sd, blocks, deltas
v = sys.argv[1]
L = pop.law_S(v); nu0 = L.truth
th = pop.static_fit(L, nu0, blocks); eff = static_eff(th); sd = static_sd(L, nu0, th)
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas); isd = ipsi_sd(L, nu0, est0)
W1, W2, W3 = L.W; W1w, W2w, W3w = L.Ww; M1, M2 = L.M
def const_pseudo(L):
    n = len(L.p)
    L.Xwa = lambda AA: np.ones((n, 1)); L.Xc = lambda: np.ones((n, 1))
    L.Xw_a = lambda a: np.ones((L.nw, 1)); L.Xw = lambda: np.ones((L.nw, 1))
def run(nu, pw_, label):
    e = static_eff(pop.static_fit(L, nu, blocks, pwrong=pw_))
    est = pop.ipsi_fit(L, nu, deltas, pwrong=pw_); ie = pop.ipsi_effects(est, deltas)
    print(f"  {label:34s} | " + " ".join(f"{(e[k]-eff[k])/sd[k]:+6.2f}" for k in eff) + " | " +
          " ".join(f"{(ie[k]-ie0[k])/isd[k]:+6.2f}" for k in ie0) + f"  it {est['_iter']} sc {est['_score']:.0e}")
dirs_w = {"W1": W1w, "W2": W2w, "W3c": W3w - .5, "W1W2": 2 * W1w * W2w}
def pg(k, f): nu = {a: b.copy() for a, b in nu0.items()}; nu["G"] = ex(lg(nu0["G"]) + k * f); return nu
def pq(nu, k, f, aonly=None):
    nu = {a: b.copy() for a, b in nu.items()}
    for a in (0, 1):
        if aonly is None or a == aonly: nu["Q"][:, a] = ex(lg(nu0["Q"][:, a]) + k * f)
    return nu
def pb(nu, k, f):
    nu = {a: b.copy() for a, b in nu.items()}; nu["B"] = ex(lg(nu0["B"]) + k * f[:, None, None]); return nu
print("perturbed-oracle searches, bias/SD: static ide iie ite | ipsi de ie te d=.5 | d=2")
for gd, qd in itertools.product(dirs_w, dirs_w):
    for kg, kq in ((1.5, 1.5), (1.5, -1.5)):
        run(pq(pg(kg, dirs_w[gd]), kq, dirs_w[qd]), False, f"g+q g:{kg}*{gd} q:{kq}*{qd}")
for gd in dirs_w:
    for kg in (-1.5, 1.5):
        run(pg(kg, dirs_w[gd]), False, f"g g:{kg}*{gd}")
