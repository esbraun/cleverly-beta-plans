"""X40 rev 2: the tuning law Q (S2), tau = 2.  Size of the (e2) derivative term.

Plan at both nodes: Shift(DELTA, cap=c_t(H_t)), with c_t either the marginal dose quantile
(DoseQuantile(Q)) or a linear quantile regression of A_t on H_t at level Q (finite-dimensional
boundary, M4).  Prints SD(D_Phi), SD(D_Psi) = SD(D_Phi + sum_t dPhi_t . IF_t), their ratio (the
SE ratio a 'term dropped' or 'scored on the population truth' arm must show), and the power of the
derived control under the shipped rule (99% interval of the SE ratio wholly below 0.93).
"""
import sys
import numpy as np
from scipy.stats import norm, truncnorm
from scipy.optimize import brentq

DELTA, BY, PHI_Y, Q = (float(v) for v in sys.argv[1:5]) if len(sys.argv) > 4 else (1.0, 3.0, 30.0, 0.5)
LO, HI, SD = -4.0, 4.0, 1.0
rng = np.random.default_rng(40_04)
def expit(x): return 1 / (1 + np.exp(-x))
def mu1(w): return 0.5 * w
def pl2(a1, w): return expit(0.4 * a1 + 0.3 * w)
def mu2(a1, l2, w): return 0.4 * a1 + 0.6 * l2 + 0.3 * w
def tn_pdf(a, mu):
    z = norm.cdf((HI - mu) / SD) - norm.cdf((LO - mu) / SD)
    return np.where((a >= LO) & (a <= HI), norm.pdf((a - mu) / SD) / (SD * z), 0.0)
def tn_cdf(a, mu):
    z = norm.cdf((HI - mu) / SD) - norm.cdf((LO - mu) / SD)
    return np.clip((norm.cdf((np.clip(a, LO, HI) - mu) / SD) - norm.cdf((LO - mu) / SD)) / z, 0, 1)
def tn_draw(mu, u):
    a, b = norm.cdf((LO - mu) / SD), norm.cdf((HI - mu) / SD)
    return mu + SD * norm.ppf(a + u * (b - a))
def shift(a, cap): return np.where(a + DELTA <= cap, a + DELTA, a)
def ratio(a, mu, cap):
    return tn_pdf(a - DELTA, mu) / tn_pdf(a, mu) * (a <= cap) + (a > cap - DELTA)

def draw(n, r):
    w = truncnorm.rvs(-2.5, 2.5, size=n, random_state=r)
    a1 = tn_draw(mu1(w), r.random(n))
    l2 = (r.random(n) < pl2(a1, w)).astype(float)
    a2 = tn_draw(mu2(a1, l2, w), r.random(n))
    return w, a1, l2, a2

N = 100_000
w, a1, l2, a2 = draw(N, rng)
S_OUT = np.quantile(a2, Q) - DELTA / 2  # the outcome's steep point sits inside node 2's band
def m2(a, l, a_1, w_): return expit(BY * (a - S_OUT) + 0.5 * l + 0.3 * a_1 + 0.2 * w_)

GRID = np.linspace(LO, HI, 801)
WTS = np.full(GRID.size, GRID[1] - GRID[0]); WTS[[0, -1]] *= 0.5
def m1(a_1, w_, cap2):
    """E[m2(d2(A2), H2) | A1 = a_1, W = w_] by quadrature, for each row."""
    out = np.zeros(len(a_1))
    for lv in (0.0, 1.0):
        p = pl2(a_1, w_) if lv else 1 - pl2(a_1, w_)
        mu = mu2(a_1, lv, w_)
        c2 = cap2(lv, a_1, w_)
        for k in range(0, len(a_1), 5_000):
            sl = slice(k, k + 5_000)
            g = tn_pdf(GRID[None, :], mu[sl, None])
            md = m2(shift(GRID[None, :], c2[sl, None]), lv, a_1[sl, None], w_[sl, None])
            out[sl] += p[sl] * ((g * md) @ WTS)
    return out

def caps_quantile(theta):
    return (lambda w_: np.full(len(w_), theta[0])), (lambda lv, a_1, w_: np.full(len(a_1), theta[1]))
def caps_qr(beta):
    b1, b2 = beta[:2], beta[2:]
    return (lambda w_: b1[0] + b1[1] * w_), (lambda lv, a_1, w_: b2[0] + b2[1] * w_ + b2[2] * lv + b2[3] * a_1)

def phi(caps, rows):
    c1, c2 = caps
    ww, aa1 = rows
    return np.mean(m1(shift(aa1, c1(ww)), ww, c2))

def report(name, caps, dcaps_params, if_cols):
    c1, c2 = caps
    cap1, cap2 = c1(w), c2(l2, a1, w)
    r1, r2 = ratio(a1, mu1(w), cap1), ratio(a2, mu2(a1, l2, w), cap2)
    mm2 = m2(a2, l2, a1, w)
    mm2d = m2(shift(a2, cap2), l2, a1, w)
    mm1 = m1(a1, w, c2)
    mm1d = m1(shift(a1, cap1), w, c2)
    Phi = mm1d.mean()
    rest = r1 * (mm2d - mm1) + mm1d - Phi
    resid_var = np.mean((r1 * r2) ** 2 * mm2 * (1 - mm2) / (1 + PHI_Y))
    var_phi = resid_var + rest.var()
    # dPhi/dparam by central differences with common rows
    sub = np.random.default_rng(7)
    ws, a1s, _, _ = draw(60_000, sub)
    grads = []
    for j in range(len(dcaps_params)):
        h = 0.02
        up = dcaps_params.copy(); up[j] += h
        dn = dcaps_params.copy(); dn[j] -= h
        f = caps_quantile if name == "dose_quantile" else caps_qr
        grads.append((phi(f(up), (ws, a1s)) - phi(f(dn), (ws, a1s))) / (2 * h))
    grads = np.array(grads)
    term = if_cols @ grads
    var_psi = resid_var + (rest + term).var()
    rho = np.sqrt(var_phi / var_psi)
    print(f"[{name}] Phi {Phi:.4f}; dPhi {np.round(grads, 4)}; SD(D_Phi) {np.sqrt(var_phi):.4f}; "
          f"SD(term) {term.std():.4f}; corr(rest, term) {np.corrcoef(rest, term)[0, 1]:.3f}; "
          f"SD(D_Psi) {np.sqrt(var_psi):.4f}; control SE ratio SD(D_Phi)/SD(D_Psi) = {rho:.3f}")
    for R in (2000, 4000, 8000):
        s = 1.0692 * rho / np.sqrt(2 * R)
        power = norm.cdf((0.93 - rho - 2.576 * s) / s)
        print(f"    derived control at R = {R}: P(99% interval wholly below 0.93) = {power:.3f}")
    return rho

import functools
print = functools.partial(print, flush=True)
print(f"DELTA {DELTA}, outcome slope {BY}, Beta precision {PHI_Y}, level {Q}; outcome steep point {S_OUT:.3f}")
# (1) marginal dose quantiles
theta = np.array([np.quantile(a1, Q), np.quantile(a2, Q)])
f1 = np.mean(np.abs(a1 - theta[0]) < 0.02) / 0.04
f2 = np.mean(np.abs(a2 - theta[1]) < 0.02) / 0.04
if_q = np.column_stack([-((a1 <= theta[0]) - Q) / f1, -((a2 <= theta[1]) - Q) / f2])
report("dose_quantile", caps_quantile(theta), theta.copy(), if_q)
# (2) linear quantile regression at level Q (pseudo-true beta solves E[H (Q - F(beta'H | H))] = 0)
H1 = np.column_stack([np.ones(N), w]); H2 = np.column_stack([np.ones(N), w, l2, a1])
def solve(H, mu):
    b = np.linalg.lstsq(H, mu, rcond=None)[0]
    for _ in range(30):
        x = H @ b
        score = H.T @ (Q - tn_cdf(x, mu)) / len(x)
        J = (H * tn_pdf(x, mu)[:, None]).T @ H / len(x)
        b = b + np.linalg.solve(J, score)
    return b, J
b1, J1 = solve(H1, mu1(w)); b2, J2 = solve(H2, mu2(a1, l2, w))
if_b1 = (H1 * (Q - (a1 <= H1 @ b1))[:, None]) @ np.linalg.inv(J1).T
if_b2 = (H2 * (Q - (a2 <= H2 @ b2))[:, None]) @ np.linalg.inv(J2).T
print(f"  pseudo-true beta1 {np.round(b1, 4)}, beta2 {np.round(b2, 4)}")
report("quantile_regression", caps_qr(np.concatenate([b1, b2])), np.concatenate([b1, b2]), np.column_stack([if_b1, if_b2]))
