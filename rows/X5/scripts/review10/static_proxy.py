"""Review 10: plan rev 8.2's IPSI calibration R rule (5.4) applied to the static family's own
readings (the 27 gated n = 2000 rows; the S8000 rows are dropped), as the nearest available proxy for an IPSI stage-1 pilot (no IPSI pilot exists).

Readings: review 9's pooled state (review9_state.json: SE ratio, coverage, bootstrap SD scaled to
4,000 draws, draws), both arms. c_i = 4000 * sd_i^2. tau_hat^2 = max(0, mean (r_i - 1)^2 -
mean sd_i^2). R: the smallest multiple of 400, at least 4,000, with the family's SE-leg pass at
least 0.95 at each row's max(0.572, c_i) and spread tau_hat, over the family's own row count.
Usage: static_proxy.py"""
import json
from pathlib import Path

import numpy as np
from scipy.stats import norm

Z99 = norm.ppf(0.995)
X, W = np.polynomial.hermite_e.hermegauss(80)
W = W / W.sum()
st = json.load(open(Path(__file__).parent.parent / "review9" / "review9_state.json"))


def row_pass(r, R, c):
    s = np.sqrt(c / R)
    return norm.cdf((1.07 - r) / s - Z99) - norm.cdf((0.93 - r) / s + Z99)


def rule(r, sd):
    c = np.maximum(0.572, 4000 * sd ** 2)
    tau = np.sqrt(max(0.0, np.mean((r - 1) ** 2) - np.mean(sd ** 2)))
    for R in range(4000, 40001, 400):
        fam = np.prod([np.sum(W * row_pass(1 + tau * X, R, ci)) for ci in c])
        if fam >= 0.95:
            return tau, R, c
    return tau, None, c


for arm in ("param", "study"):
    rows = [x for x in st[arm] if x[0] != "S8000"]  # the 27 gated n = 2000 rows
    r = np.array([x[2] for x in rows])
    sd = np.array([x[4] for x in rows])
    tau, R, c = rule(r, sd)
    print(f"{arm}: {len(rows)} rows, mean SE ratio {r.mean():.4f}, rms |r - 1| "
          f"{np.sqrt(np.mean((r - 1) ** 2)):.4f}, mean sd {np.sqrt(np.mean(sd ** 2)):.4f}, "
          f"c range {c.min():.2f}-{c.max():.2f}; tau_hat {tau:.4f}; rule R {R}"
          f"{' (refuses: > 12,000)' if R is None or R > 12000 else ''}")
    for law in ("S", "Sv", "S0", "S_cont"):
        sub = [i for i, x in enumerate(rows) if x[0] == law]
        if not sub:
            continue
        t2, R2, _ = rule(r[sub], sd[sub])
        print(f"   {law:6s} {len(sub):2d} rows: SE ratios {np.round(r[sub], 3).tolist()} "
              f"tau_hat {t2:.4f}, rule R over these rows {R2}")


# Two-law, 22-row families built from the static gated readings (each law's rows repeated in order
# to 11), taken as the truth, read at stage 1 with 4,000 draws a law: P(the rule refuses).
def refuse_prob(t, c, sims=20000, seed=3):
    rng = np.random.default_rng(seed)
    s = np.sqrt(c / 4000)
    r = t + rng.standard_normal((sims, len(t))) * s
    tau = np.sqrt(np.maximum(0, np.mean((r - 1) ** 2, 1) - np.mean(s ** 2)))
    grid = np.linspace(0, 0.04, 321)
    cc = np.maximum(0.572, c)
    need = []
    for tg in grid:
        R = next((R for R in range(4000, 12001, 400)
                  if np.prod([np.sum(W * row_pass(1 + tg * X, R, ci)) for ci in cc]) >= 0.95), None)
        need.append(R or 10**9)
    need = np.array(need)
    Rs = need[np.clip(np.searchsorted(grid, tau), 0, len(grid) - 1)]
    return float(np.mean(Rs > 12000)), int(np.median(Rs[Rs <= 12000])) if (Rs <= 12000).any() else None


print("two-law 22-row families from the gated (param) readings (as truth, and halfway to 1), stage 1 at 4,000 a law:")
rows = [x for x in st["param"] if x[0] != "S8000"]
laws = ("S", "Sv", "S0", "S_cont")
for i, a in enumerate(laws):
    for b in laws[i + 1:]:
        t, c = [], []
        for law in (a, b):
            sub = [x for x in rows if x[0] == law]
            for k in range(11):
                t.append(sub[k % len(sub)][2]); c.append(4000 * sub[k % len(sub)][4] ** 2)
        p, Rm = refuse_prob(np.array(t), np.array(c))
        ph, Rh = refuse_prob(1 + 0.5 * (np.array(t) - 1), np.array(c))
        print(f"  {a:6s} + {b:6s}: readings as truth: P(rule refuses) {p:.3f}, median R when not {Rm}; "
              f"halfway to 1: {ph:.3f}, {Rh}")
