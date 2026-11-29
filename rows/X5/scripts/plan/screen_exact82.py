"""Plan rev 8.2: review 9's screen_recompute.py with the exact refusal boundaries of 5.1.

The only change from review 9's script: the coverage boundary is the coverage at which the run's
exact 99% Clopper-Pearson lower end reaches 0.92, and the upper SE boundary is
1.07 + 2.5758 sqrt(c/R). Review 9's docstring follows.

Review 9: an independent recompute of plan rev 8.1's calibration screen (5.1) and its run.

Shares no code with route_predict.py or ready_predict8.py. Model:
- the 27 gated rows of route_state_pooled.json ("param" arm, laws S, Sv, S0, S_cont at n = 2000);
  each row's SE-ratio pilot SD is its 4,000-draw bootstrap SD, its dispersion c = 4000 sd^2;
- within a law, a shared normal component carries a share rho of each leg's noise;
- stage 1: 4,000 draws; a row beyond z_B = bonferroni_z(27) on either leg is confirmed; a row in
  (2.5758, z_B] on either leg sends its law to stage 2 (16,000 pooled draws), where a row beyond
  z_B is confirmed and every other row of the law is cleared;
- refusal (rev 8.1): a confirmed row refuses only when its family-wise interval (reading
  +- z_B SD) lies wholly in SE < 0.93 + 2.5758 sqrt(c/R), or coverage < 0.92 + 2.5758
  sqrt(.95 .05 / R), or SE > 1.07, with c = max(0.572, the row's c);
- the run at R = 8,000: SE ratio ~ N(true, c_true / R) with the row's own c; coverage
  Binomial(R, p) with an exact (Clopper-Pearson) 99% interval; the four readings of 5.1.
Usage: python screen_recompute.py ../route/route_state_pooled.json [sims]
"""
import json
import sys

import numpy as np
from scipy.stats import beta, norm

Z99 = norm.ppf(0.995)
ZB = norm.ppf(1 - 0.005 / 27)
C_PLAN = 0.572
R_RUN = 8000


def cp(k, n):
    lo = np.where(k > 0, beta.ppf(0.005, k, n - k + 1), 0.0)
    hi = np.where(k < n, beta.ppf(0.995, k + 1, n - k), 1.0)
    return lo, hi


def run_read(x_true, p_true, c_true, rng, R=R_RUN):
    sd = np.sqrt(c_true / R)
    x = x_true + sd * rng.standard_normal(x_true.shape)
    k = rng.binomial(R, p_true)
    lo, hi = cp(k, R)
    slo, shi = x - Z99 * sd, x + Z99 * sd
    calib = (slo > 0.93) & (shi < 1.07) & (lo > 0.92) & (hi < 0.98)
    cons = ~calib & (slo > 1.0) & (slo <= 1.07) & (lo >= 0.92)
    fs = ~calib & ~cons & (slo <= 1.0) & (shi >= 1.0) & (hi >= 0.95)
    sus = ~calib & ~cons & ~fs
    return calib, cons, fs, sus


def exact_cov_bound(R):
    """The coverage p at which the exact 99% lower end of Binomial(R, p) / R reaches 0.92."""
    k = np.arange(int(0.90 * R), int(0.96 * R))
    lo, _ = cp(k, R)
    return k[np.argmax(lo >= 0.92)] / R


def screen(se, p, s1, c, law_ids, rho, rng, R=R_RUN):
    """Returns (confirmed, refused) per simulated family, rows on the last axis."""
    sims, k = se.shape
    nl = law_ids.max() + 1
    a, b = np.sqrt(rho), np.sqrt(1 - rho)
    def noise():
        sh = rng.standard_normal((sims, nl))[:, law_ids]
        return a * sh + b * rng.standard_normal((sims, k))
    cb1 = np.sqrt(0.95 * 0.05 / 4000)
    x1 = se + s1 * noise()
    q1 = p + np.sqrt(p * (1 - p) / 4000) * noise()
    d1, e1 = np.abs(x1 - 1) / s1, np.abs(q1 - 0.95) / cb1
    conf1 = (d1 > ZB) | (e1 > ZB)
    zone_row = ((d1 > Z99) & (d1 <= ZB)) | ((e1 > Z99) & (e1 <= ZB))
    zone_law = np.zeros((sims, nl), bool)
    for L in range(nl):
        zone_law[:, L] = zone_row[:, law_ids == L].any(axis=1)
    zl = zone_law[:, law_ids]
    x2 = (x1 + 3 * (se + s1 / np.sqrt(3) * noise())) / 4
    q2 = (q1 + 3 * (p + np.sqrt(p * (1 - p) / 12000) * noise())) / 4
    s2, cb2 = s1 / 2, cb1 / 2
    conf2 = zl & ~conf1 & ((np.abs(x2 - 1) / s2 > ZB) | (np.abs(q2 - 0.95) / cb2 > ZB))
    lo_se = 0.93 + Z99 * np.sqrt(np.maximum(C_PLAN, c) / R)
    lo_cv = exact_cov_bound(R)
    hi_se = 1.07 + Z99 * np.sqrt(np.maximum(C_PLAN, c) / R)
    def region(x, q, s, cb):
        return (x + ZB * s < lo_se) | (q + ZB * cb < lo_cv) | (x - ZB * s > hi_se)
    ref = (conf1 & region(x1, q1, s1, cb1)) | (conf2 & region(x2, q2, s2, cb2))
    return conf1 | conf2, ref


def family(rows, state, rho, sims, rng, run_c_floor=False):
    law_names = sorted({r[0] for r in rows})
    law_ids = np.array([law_names.index(r[0]) for r in rows])
    se_r = np.array([r[2] for r in rows]); p_r = np.array([r[3] for r in rows])
    s1 = np.array([r[4] for r in rows]); c = 4000 * s1 ** 2
    if state == "nominal":
        se_t, p_t = np.ones_like(se_r), np.full_like(p_r, 0.95)
    elif state == "central":
        se_t, p_t = se_r, p_r
    elif state == "half":
        se_t, p_t = 1 + (se_r - 1) / 2, 0.95 + (p_r - 0.95) / 2
    se = np.broadcast_to(se_t, (sims, len(rows))).copy()
    p = np.broadcast_to(p_t, (sims, len(rows))).copy()
    conf, ref = screen(se, p, s1, c, law_ids, rho, rng)
    ready = ~ref.any(axis=1)
    cr = np.maximum(C_PLAN, c) if run_c_floor else c
    calib, cons, fs, sus = run_read(se, p, np.broadcast_to(cr, se.shape), rng)
    ok = ready & ~sus.any(axis=1)
    return ready.mean(), ok.mean(), conf.any(axis=1).mean(), cons.any(axis=1)[ready].mean(), sus.sum(0) / sims


def single_row(r_true, p_true, sims, rng):
    se = np.full((sims, 1), r_true); p = np.full((sims, 1), p_true)
    s1 = np.array([np.sqrt(C_PLAN / 4000)]); c = np.array([C_PLAN])
    conf, ref = screen(se, p, s1, c, np.array([0]), 0.0, rng)
    calib, cons, fs, sus = run_read(se, p, np.broadcast_to(c, se.shape), rng)
    return ref.mean(), (conf & ~ref).mean(), sus.mean(), cons.mean(), (conf & ~ref & sus).mean()


def main():
    st = json.load(open(sys.argv[1]))
    sims = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
    rng = np.random.default_rng(99)
    print(f"z_B = {ZB:.4f}; SE refusal bound at c = 0.572: {0.93 + Z99 * np.sqrt(C_PLAN / R_RUN):.4f}; "
          f"coverage refusal bound (exact) {exact_cov_bound(R_RUN):.4f}; upper SE bound at c = 0.572: "
          f"{1.07 + Z99 * np.sqrt(C_PLAN / R_RUN):.4f}")
    for arm in ("param", "study"):
        rows = [r for r in st[arm] if r[0] in ("S", "Sv", "S0", "S_cont")]
        print(f"arm {arm}: {len(rows)} rows")
        for state in ("nominal", "central", "half"):
            for rho in (0.0, 0.5):
                P, ok, anyconf, cons, sus = family(rows, state, rho, sims, rng)
                top = np.argsort(-sus)[:3]
                print(f"  {state:8s} rho={rho}: ready {P:.3f}; ready and no defect suspect {ok:.3f}; "
                      f"some row confirmed (diagnosis owed) {anyconf:.3f}; some row conservative | ready {cons:.3f}; "
                      "likeliest suspects " + ", ".join(f"{rows[i][0]} {rows[i][1]} {sus[i]:.3f}" for i in top))
    print("single row at c = 0.572 (anti side: coverage 2 Phi(1.96 r) - 1; conservative side: 0.95):")
    print("  true r  P(refused)  P(confirmed, sent to run)  P(run: suspect)  P(run: conservative)  P(sent to run and suspect)")
    for r in (0.90, 0.92, 0.93, 0.94, 0.95, 0.96, 0.97, 1.0, 1.06, 1.07, 1.08, 1.09, 1.10, 1.12):
        p = 2 * norm.cdf(1.96 * r) - 1 if r < 1 else 0.95
        a = single_row(r, p, sims, rng)
        print(f"  {r:.2f}  {a[0]:.3f}  {a[1]:.3f}  {a[2]:.3f}  {a[3]:.3f}  {a[4]:.3f}")
    print("single row, SE ratio 1, coverage p:")
    for p in (0.94, 0.935, 0.93, 0.927, 0.925, 0.92):
        a = single_row(1.0, p, sims, rng)
        print(f"  p {p:.3f}: refused {a[0]:.3f}, sent to run {a[1]:.3f}, run suspect {a[2]:.3f}")
    # coverage 50% point of the run's exact interval at R = 8,000
    ks = np.arange(7300, 7500)
    lo, _ = cp(ks, R_RUN)
    print(f"run at R = 8,000: exact 99% lower end reaches 0.92 at coverage {ks[np.argmax(lo >= 0.92)] / R_RUN:.4f}")
    # designed family pass, iid spread tau, at R = 4,000 and 8,000 (SE leg, c = 0.572)
    X, W = np.polynomial.hermite_e.hermegauss(80); W = W / W.sum()
    for tau in (0.0, 0.005, 0.01, 0.015):
        out = []
        for R in (4000, 8000):
            sd = np.sqrt(C_PLAN / R)
            r = 1 + tau * X
            pr = norm.cdf((1.07 - Z99 * sd - r) / sd) - norm.cdf((0.93 + Z99 * sd - r) / sd)
            out.append(float(np.sum(W * pr)) ** 27)
        print(f"  iid spread tau {tau:.3f}: 27-row SE-leg pass {out[0]:.3f} at R = 4,000, {out[1]:.3f} at 8,000")


if __name__ == "__main__":
    main()
