"""Review 8: an independent check of plan rev 8, 2.3 steps 3, 4 and 7 (no code shared with pop.py).

A random finite law: W 5 levels, A, Z, Y binary, M 3 levels. theta(a', a*) =
E_W sum_{z,m} b(a', z, m, W) q(z | a', W) p(m | a*, W). Nuisances g, q, pm = p(m | a, w), r and
b are perturbed at random (all at once, then each alone); u and v are the exact conditional
expectations under the true law (the population regressions of 2.3 steps 2 and 6).
EIF: D = H_Y (Y - b) + 1{A=a'}/g(a') du (Z - q(1|a',W)) + 1{A=a*}/g(a*) (Ytilde - v) + v - theta,
H_Y = 1{A=a'}/g(a') q(Z|a')/r(Z|a',M) pm(M|a*)/pm(M|a').
Tilts as the plan: q column 1{A=a'} sign(du), weight |H_Z|; b column 1{A=a'}, weight H_Y at
q~; v column 1{A=a*}, weight 1/g(a*). Prints max |P D(eta~)| over blocks and configurations,
and the same for three mutations: M6 (no sign), M8 (b tilt before q, H_Y at q-hat), and the
v tilt with weight 1 (column 1{A=a*}) instead of 1/g (uninformative here: u and v are exact, so
the v score is 0 at any weight).
Usage: indep_weighted.py"""
import itertools
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

rng = np.random.default_rng(8)
NW, NM = 5, 3
pw = rng.dirichlet(np.ones(NW))
g1 = rng.uniform(0.25, 0.75, NW)                      # P(A=1|w)
qz = rng.uniform(0.2, 0.8, (2, NW))                   # P(Z=1|a,w)
pm = rng.dirichlet(np.ones(NM), (2, 2, NW))           # P(m|a,z,w)
by = rng.uniform(0.1, 0.9, (2, 2, NM, NW))            # P(Y=1|a,z,m,w)
cells = [(w, a, z, m, y) for w in range(NW) for a in (0, 1) for z in (0, 1) for m in range(NM) for y in (0, 1)]
W, A, Z, M, Y = (np.array(c) for c in zip(*cells))
pa = np.where(A == 1, g1[W], 1 - g1[W]); pz = np.where(Z == 1, qz[A, W], 1 - qz[A, W])
p = pw[W] * pa * pz * pm[A, Z, W, M] * np.where(Y == 1, by[A, Z, M, W], 1 - by[A, Z, M, W])
# true derived nuisances
pm_a = np.einsum("azwm,azw->awm", pm, np.stack([1 - qz, qz], 1))   # p(m|a,w)
pz_amw = (np.stack([1 - qz, qz], 1)[..., None] * pm) / pm_a[:, None]  # p(z|a,m,w), (a,z,w,m)
truth = dict(g=g1, q=qz, pm=pm_a, r=pz_amw, b=by)


def theta_true(ap, as_):
    return sum(pw[w] * sum(by[ap, z, m, w] * (qz[ap, w] if z else 1 - qz[ap, w]) * pm_a[as_, w, m]
                           for z in (0, 1) for m in range(NM)) for w in range(NW))


def perturb(nu, keys, s):
    out = {k: v.copy() for k, v in nu.items()}
    r_ = np.random.default_rng(s)
    if "g" in keys: out["g"] = expit(logit(nu["g"]) + r_.normal(0, .5, NW))
    if "q" in keys: out["q"] = expit(logit(nu["q"]) + r_.normal(0, .7, (2, NW)))
    if "pm" in keys:
        x = np.log(nu["pm"]) + r_.normal(0, .5, nu["pm"].shape); out["pm"] = np.exp(x) / np.exp(x).sum(-1, keepdims=True)
    if "r" in keys:
        r1 = expit(logit(nu["r"][:, 1]) + r_.normal(0, .7, nu["r"][:, 1].shape)); out["r"] = np.stack([1 - r1, r1], 1)
    if "b" in keys: out["b"] = expit(logit(nu["b"]) + r_.normal(0, .7, nu["b"].shape))
    return out


def wsolve(off, col, y, wt):
    """Weighted logistic tilt: solve sum wt col (y - expit(off + e col)) = 0."""
    f = lambda e: np.sum(wt * col * (y - expit(off + e * col)))
    return brentq(f, -30, 30, xtol=1e-15)


def fit(nu, ap, as_, mode="plan"):
    g = np.where(A == 1, nu["g"][W], 1 - nu["g"][W])
    gap = nu["g"][W] if ap else 1 - nu["g"][W]; gas = nu["g"][W] if as_ else 1 - nu["g"][W]
    # u(z, w) = E[b(a', z, M, W) | A = a*, W] under the true law (counterfactual regression)
    u = np.einsum("zmw,wm->zw", nu["b"][ap], pm_a[as_])
    du = (u[1] - u[0])[W]
    hz = (A == ap) / gap * du
    Q = nu["q"].copy(); B = nu["b"].copy()

    def qtilt(Q):
        col = ((A == ap) * (np.sign(du) if mode != "M6" else 1.0)).astype(float)
        wt = p * np.abs(hz)
        if np.any(wt * col != 0):
            e = wsolve(logit(Q[A, W]), col, Z, wt)
            Q = Q.copy(); Q[ap] = expit(logit(Q[ap]) + e * (np.sign(u[1] - u[0]) if mode != "M6" else 1.0))
        return Q

    def hy_of(Q):
        qzz = np.where(Z == 1, Q[ap, W], 1 - Q[ap, W])
        return (A == ap) / gap * qzz / nu["r"][ap, Z, W, M] * nu["pm"][as_, W, M] / nu["pm"][ap, W, M]

    def btilt(B, Q):
        e = wsolve(logit(B[A, Z, M, W]), (A == ap).astype(float), Y, p * hy_of(Q))
        B = B.copy(); B[ap] = expit(logit(B[ap]) + e)
        return B

    if mode == "M8":
        B = btilt(B, Q); Q = qtilt(Q)
    else:
        Q = qtilt(Q); B = btilt(B, Q)
    yt = B[ap, 0, M, W] * (1 - Q[ap, W]) + B[ap, 1, M, W] * Q[ap, W]     # Ytilde(M, W)
    # v(a, w) = E[Ytilde | A = a, W = w] under the true law
    num = np.zeros((2, NW)); den = np.zeros((2, NW))
    np.add.at(num, (A, W), p * yt); np.add.at(den, (A, W), p)
    V = num / den
    wv = p * (A == as_) / (gas if mode != "Mv" else 1.0)
    e = wsolve(logit(V[A, W]), (A == as_).astype(float), yt, wv)
    Vt = expit(logit(V[as_]) + e)
    th = np.sum(pw * Vt)
    D = hy_of(Q) * (Y - B[A, Z, M, W]) + (A == ap) / gap * du * (Z - Q[ap, W]) \
        + (A == as_) / gas * (yt - Vt[W]) + Vt[W] - th
    return th, np.sum(p * D)


blocks = [(1, 1), (1, 0), (0, 0)]
keys = ["g", "q", "pm", "r", "b"]
configs = [()] + [(k,) for k in keys] + list(itertools.combinations(keys, 2)) + [tuple(keys)]
for mode in ("plan", "M6", "M8", "Mv"):
    worst, worst_bias = 0.0, {}
    for s, c in enumerate(configs):
        nu = perturb(truth, c, 100 + s)
        for ap, as_ in blocks:
            th, pd_ = fit(nu, ap, as_, mode)
            worst = max(worst, abs(pd_))
            worst_bias[c] = max(worst_bias.get(c, 0), abs(th - theta_true(ap, as_)))
    print(f"{mode:4s}: max |P D(eta~)| over {len(configs)} configurations x 3 blocks = {worst:.2e}")
    if mode == "plan":
        cons = [c for c in configs if worst_bias[c] < 1e-12]
        print("      configurations with |theta~ - theta| < 1e-12:", ["+".join(c) or "none" for c in cons])
