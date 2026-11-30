"""Predicted outcome of the static calibration family under each candidate route (route.md).

Usage: python route_predict.py STATE_JSON [sims]   (STATE_JSON from route_read.py)

Generalizes ../plan/ready_predict8.py (same pilot model: SE-ratio readings normal with the row's
bootstrap SD scaled to 4,000 draws, coverage binomial, a shared within-law component carrying a
share rho of the variance, stage 1 at 4,000 draws, stage 2 at 16,000 pooled draws for a law with
a row in the 2.576-3.56 SD zone) and adds, after a pass, the run at R and its four readings:
calibrated (99% SE-ratio interval inside (0.93, 1.07) and 99% coverage interval inside
(0.92, 0.98)); conservative (guide "Red cells": SE-ratio interval wholly above 1, lower end
<= 1.07, coverage lower end >= 0.92); finite-sample red (SE-ratio interval contains 1 and coverage
upper end >= 0.95); defect suspect (anything else). A run "succeeds" when no gated row is a
defect suspect (finite-sample reds then go to owner rows, conservative rows to the
conservative-SE owner, as the guide allows).

Screens (`refuses`), applied at the confirming stage, Bonferroni z = 3.5608 over 27 rows:
- "exact": the plan rev 8.1 rule (ready_predict8 "revised"): a departure from SE ratio 1 or
  coverage 0.95 confirmed on the anti-conservative side refuses; a confirmed SE-ratio interval
  (99%) wholly above 1.07 refuses; a conservative-only departure goes to the run.
- "gate": refuse only a row confirmed to sit where the run more likely than not reads it a
  defect suspect: SE ratio + 3.56 SD below 0.93 + 2.576 sd_R (0.961 at R = 4,000), coverage
  + 3.56 SD below 0.92 + 2.576 sqrt(.95 .05 / R) (0.929), or the same suspect test above 1.07
  as "exact". A row confirmed off 1 but not in those regions goes to the run and is read there.
- "pred": no refusal on a departure as such. After stage 1 (and stage 2 where owed) R is set by
  the guide's predictive rule ("Sizing"): the smallest multiple of 400 in [4,000, R_MAX] at which
  the product over the gated rows of P(row accepted at the run) is at least 0.95, where a row is
  accepted when it reads calibrated or conservative, and its true SE ratio and coverage are
  predicted as normal around the confirming stage's reading with that stage's SD. No such R
  refuses the declaration.
Truth states: "central" (the readings), "eb" (each leg shrunk toward nominal by its estimated
between-row variance tau^2, as calib_correct_hr.py), "half" (halfway to nominal), "nominal".
"""
import json
import sys

import numpy as np
from scipy.stats import norm

Z99, ZB = 2.5758, 3.5608
C_FLOOR = 0.572


def states(rows):
    st = [tuple(r[:5]) for r in rows]
    se = np.array([r[2] for r in st]); cv = np.array([r[3] for r in st])
    n = np.array([r[5] for r in rows], float)
    sd_se = np.array([r[4] for r in st]) * np.sqrt(4000 / n)
    sd_cv = np.sqrt(cv * (1 - cv) / n)
    t2s = max(0.0, np.mean((se - 1) ** 2 - sd_se ** 2))
    t2c = max(0.0, np.mean((cv - 0.95) ** 2 - sd_cv ** 2))
    ks, kc = t2s / (t2s + sd_se ** 2), t2c / (t2c + sd_cv ** 2)
    eb = [(lw, k, 1 + a * (x - 1), 0.95 + b * (c - 0.95), s)
          for (lw, k, x, c, s), a, b in zip(st, ks, kc)]
    half = [(lw, k, 1 + (x - 1) / 2, 0.95 + (c - 0.95) / 2, s) for lw, k, x, c, s in st]
    nom = [(lw, k, 1.0, 0.95, s) for lw, k, x, c, s in st]
    return {"nominal": nom, "central": st, "eb": eb, "half": half}, np.sqrt(t2s), np.sqrt(t2c)


def refuses(rule, x, cv, s, n_draws, R):
    if rule == "pred":
        return np.zeros(len(x), bool)
    cb = np.sqrt(0.95 * 0.05 / n_draws)
    suspect_hi = x - Z99 * s > 1.07
    if rule == "exact":
        conf_se = np.abs(x - 1) / s > ZB
        conf_cv = np.abs(cv - 0.95) / cb > ZB
        anti = (conf_se & (x < 1)) | (conf_cv & (cv < 0.95))
        return anti | ((conf_se | conf_cv) & suspect_hi)
    sd_r = np.sqrt(C_FLOOR / R)
    lo_se = 0.93 + Z99 * sd_r
    lo_cv = 0.92 + Z99 * np.sqrt(0.95 * 0.05 / R)
    return (x + ZB * s < lo_se) | (cv + ZB * cb < lo_cv) | (x - ZB * s > 1.07)


R_GRID = np.arange(4000, 12001, 400)
R_MAX = 12000


def accept_prob(x, s, q, nq, R):
    """Predictive P(calibrated or conservative at R) per row, SE leg times coverage leg."""

    sd = np.sqrt(C_FLOOR / R)
    v = np.sqrt(s ** 2 + sd ** 2)
    p_se = norm.cdf((1.07 + Z99 * sd - x) / v) - norm.cdf((0.93 + Z99 * sd - x) / v)
    hw = Z99 * np.sqrt(0.95 * 0.05 / R)
    vq = np.sqrt(q * (1 - q) / nq + 0.95 * 0.05 / R)
    p_cv = norm.cdf((q - 0.92 - hw) / vq)  # lower leg; the upper (0.98) leg needs over-coverage
    return p_se * p_cv


def size_r(x, s, q, nq):
    for R in R_GRID:
        if np.prod(accept_prob(x, s, q, nq, R)) >= 0.95:
            return int(R)
    return None


def simulate(state, rho, rule, R, rng, sims):
    laws = sorted({r[0] for r in state})
    a, b = np.sqrt(rho), np.sqrt(1 - rho)
    tally = dict(passed=0, success=0, all_green=0, fs_red=0, suspect=0, cons=0)
    refuse_law = {lw: 0 for lw in laws}
    per = {lw: (np.array([r[2] for r in state if r[0] == lw]),
                np.array([r[3] for r in state if r[0] == lw]),
                np.array([r[4] for r in state if r[0] == lw])) for lw in laws}
    r_used = []
    for _ in range(sims):
        refused = False
        est = []
        for lw in laws:
            se, p, bsd = per[lw]
            k = len(se)
            sh = rng.standard_normal(2)
            x = se + bsd * (a * sh[0] + b * rng.standard_normal(k))
            q = p + np.sqrt(p * (1 - p) / 4000) * (a * sh[1] + b * rng.standard_normal(k))
            cb = np.sqrt(0.95 * 0.05 / 4000)
            dse, dcv = np.abs(x - 1) / bsd, np.abs(q - 0.95) / cb
            zone = np.any((dse > Z99) & (dse <= ZB)) or np.any((dcv > Z99) & (dcv <= ZB))
            bad = refuses(rule, x, q, bsd, 4000, R)
            if zone:
                e = rng.standard_normal(2)
                y = se + bsd / np.sqrt(3) * (a * e[0] + b * rng.standard_normal(k))
                yq = p + np.sqrt(p * (1 - p) / 12000) * (a * e[1] + b * rng.standard_normal(k))
                bad2 = refuses(rule, (x + 3 * y) / 4, (q + 3 * yq) / 4, bsd / 2, 16000, R)
                stage1_conf = (dse > ZB) | (dcv > ZB)
                bad = np.where(stage1_conf, bad, bad2)
                est.append(((x + 3 * y) / 4, bsd / 2, (q + 3 * yq) / 4, 16000))
            else:
                est.append((x, bsd, q, 4000))
            if rule == "pred":
                continue
            if np.any(bad):
                refuse_law[lw] += 1
                refused = True
        if rule == "pred":
            Rr = size_r(np.concatenate([e[0] for e in est]), np.concatenate([e[1] for e in est]),
                        np.concatenate([e[2] for e in est]),
                        np.concatenate([np.full(len(e[0]), e[3]) for e in est]))
            if Rr is None:
                refused = True
                refuse_law[laws[0]] += 0
            else:
                r_used.append(Rr)
        else:
            Rr = R
        if refused:
            continue
        tally["passed"] += 1
        n_sus = n_fs = n_cons = 0
        for lw in laws:
            se, p, bsd = per[lw]
            k = len(se)
            sd = np.sqrt(np.maximum(C_FLOOR, bsd ** 2 * 4000) / Rr)
            sh = rng.standard_normal(2)
            x = se + sd * (a * sh[0] + b * rng.standard_normal(k))
            q = p + np.sqrt(p * (1 - p) / Rr) * (a * sh[1] + b * rng.standard_normal(k))
            hw = Z99 * np.sqrt(np.clip(q * (1 - q), 1e-9, None) / Rr)
            calib = (x - Z99 * sd > 0.93) & (x + Z99 * sd < 1.07) & (q - hw > 0.92) & (q + hw < 0.98)
            cons = ~calib & (x - Z99 * sd > 1) & (x - Z99 * sd <= 1.07) & (q - hw >= 0.92)
            fs = ~calib & ~cons & (x - Z99 * sd <= 1) & (x + Z99 * sd >= 1) & (q + hw >= 0.95)
            n_cons += cons.sum(); n_fs += fs.sum(); n_sus += np.sum(~calib & ~cons & ~fs)
        tally["cons"] += n_cons
        tally["fs_red"] += n_fs > 0
        tally["suspect"] += n_sus > 0
        tally["success"] += n_sus == 0
        tally["all_green"] += (n_sus + n_fs + n_cons) == 0
    P = tally["passed"]
    rq = np.percentile(r_used, [10, 50, 90]).astype(int).tolist() if r_used else None
    return (P / sims, tally["success"] / sims, rq,
            {k: (tally[k] / P if P else float("nan")) for k in ("all_green", "fs_red", "suspect", "cons")},
            {k: v / sims for k, v in refuse_law.items()})


def main():
    path = sys.argv[1]
    sims = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
    st = json.load(open(path))
    routes = []
    # Eric's route (plan rev 8.1): study learners; S gated at n = 8000; S n = 2000 read.
    if "S8000" in {r[0] for r in st["study"]}:
        routes.append(("E   Eric: study h/r, S at 8000, exact screen", "study",
                       lambda r: r[0] != "S", "exact", 4000))
        routes.append(("E'  Eric's shape, param h/r, S at 8000, exact screen", "param",
                       lambda r: r[0] != "S", "exact", 4000))
    routes += [
        ("A   param h/r, all at 2000, exact screen", "param", lambda r: "8000" not in r[0], "exact", 4000),
        ("B   param h/r, all at 2000, gate-matched screen", "param", lambda r: "8000" not in r[0], "gate", 4000),
        ("B8  as B at R = 8,000", "param", lambda r: "8000" not in r[0], "gate", 8000),
        ("C   study h/r, all at 2000, gate-matched screen", "study", lambda r: "8000" not in r[0], "gate", 4000),
        ("P   param h/r, all at 2000, guide predictive R in [4,000, 12,000]", "param",
         lambda r: "8000" not in r[0], "pred", None),
        ("Ps  study h/r, all at 2000, guide predictive R", "study", lambda r: "8000" not in r[0], "pred", None),
    ]
    rng = np.random.default_rng(20261203)
    for title, arm, keep, rule, R in routes:
        rows = [r for r in st[arm] if keep(r)]
        ss, ts, tc = states(rows)
        print(f"{title}  [{len(rows)} rows; tau SE {ts:.4f}, coverage {tc:.4f}]")
        for name in ("nominal", "central", "eb", "half"):
            for rho in (0.0, 0.5):
                P, ok, rq, g, by = simulate(ss[name], rho, rule, R, rng, sims)
                print(f"  {name:8s} rho={rho}: ready {P:.3f}; ready and no defect suspect {ok:.3f}"
                      + (f" (R 10/50/90%: {rq})" if rule == "pred" else "") +
                      f" | given ready: all calibrated {g['all_green']:.3f}, some finite-sample red "
                      f"{g['fs_red']:.3f}, some suspect {g['suspect']:.3f}, conservative rows "
                      f"{g['cons']:.2f} | refused by " + ", ".join(f"{k} {v:.2f}" for k, v in by.items()))


if __name__ == "__main__":
    main()
