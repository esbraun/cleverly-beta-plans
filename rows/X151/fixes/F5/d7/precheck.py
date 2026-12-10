"""X151-F5 D7 precheck: the forecast that sizes the cells (declaration.md "Forecast").

  python precheck.py [--sims 400] [--cache FILE] [--pool-null 0.945] [--true 32] [--size]

Source: D5's units (../d5/result/units/9daf50e223_a8e33bfe54), the ATT/ATC of every D7 cell, an
unerrored fit with an interval. D5 fitted the same laws at the same settings on another seed
stream, so its c_lab distribution and its coverage per c_lab bin are the D7 forecast. D5's
`lo_b0`, `hi_b0` is the corrected interval at b = 0, which the library ships for an unclustered
fit (the A2 term is zero there); `lo`, `hi` is the uncorrected interval (the raw control).

Four scenarios, each simulated `--sims` times per cell at d7cells R, then read through
d7_select.judge (rule 2' at `--pool-null`) at every candidate:

- predictive: per cell and fine c_lab bin, coverage drawn once a simulation from the Jeffreys
  posterior Beta(x + 1/2, n - x + 1/2) of D5's count (a bin under BIN_MIN = 200 fits takes the
  cell's pooled count); c_lab resampled from D5's draws of the cell. This is the forecast.
- plausible: the sizing truth at the plausible true candidate F* (`--true`): per cell and fine
  bin, D5's point coverage raised to the per-cell bar 0.935 where it is under it (the
  max(bar, c_hat) of the project's R rule), so every candidate from F* up truly meets rule 1'.
  P(family pass at F*), that F* and every larger candidate pass, is the sizing figure.
- design (a stress test, not a gate): coverage 0.932 in c_lab [20, 40) (the X151-F15 figure)
  and 0.950 elsewhere, in every cell. It shows the rules' power on the question D7 asks; no
  outcome of it is required.
- null: coverage 0.950 everywhere. Every candidate should pass: the family's false-fail rate.

Reported per scenario and candidate: P(pass), P(family pass) (it and every larger candidate pass,
which monotone selection needs), P(selected), the expected supported fits of the pooled band
[F_att, 2F_att) (the boundary band; target >= 1000), and in the predictive scenario P(raw control
fails) at each candidate. `--size` prints P(family pass at F*) in the plausible scenario over
the R grid (multiples of 400) and the smallest R that reaches 0.95.
"""

from __future__ import annotations

import argparse
import glob
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import d7_select as S
import d7cells as C

D5UNITS = os.path.join(HERE, "..", "d5", "result", "units", "9daf50e223_a8e33bfe54")
EDGES = (0, 20, 24, 28, 32, 40, 48, 60, 80, 120, 160, 320, np.inf)
BIN_MIN = 200
TRUE_F = 28.0  # the plausible true candidate (declaration.md "Forecast")
TAU_SIZE = 0.935  # the plausible scenario raises a bin to the per-cell bar
COLS = ("rep", "est", "truth", "c_lab", "lo", "hi", "lo_b0", "hi_b0", "err")


def d5_rows(cache=None):
    if cache and os.path.exists(cache):
        return pd.read_pickle(cache)
    out = []
    for c in C.CELLS:
        fs = sorted(glob.glob(os.path.join(D5UNITS, c["name"], "*.csv.gz")))
        d = pd.concat(
            [pd.read_csv(f, usecols=lambda k: k in COLS) for f in fs], ignore_index=True
        )
        d = d[d["est"].isin(C.TREATED) & d["err"].isna() & d["lo_b0"].notna()].copy()
        d["cell"] = c["name"]
        out.append(d)
    D = pd.concat(out, ignore_index=True)
    D["cov"] = (D["lo_b0"] <= D["truth"]) & (D["truth"] <= D["hi_b0"])
    D["cov_raw"] = (D["lo"] <= D["truth"]) & (D["truth"] <= D["hi"])
    if cache:
        D.to_pickle(cache)
    return D


def bin_of(c_lab):
    return np.searchsorted(np.asarray(EDGES[1:-1]), c_lab, side="right")


def counts(g, col):
    """{bin: (x, n)} of one cell-estimand, a bin under BIN_MIN replaced by the cell's pooled count."""
    b = bin_of(g["c_lab"].to_numpy())
    cov = g[col].to_numpy()
    X, N = int(cov.sum()), len(cov)
    out = {}
    for k in range(len(EDGES) - 1):
        m = b == k
        n = int(m.sum())
        out[k] = (int(cov[m].sum()), n) if n >= BIN_MIN else (X, N)
    return out


def coverage_fn(scenario, cnt, cnt_raw, rng):
    """Per-bin coverage of one simulation: {bin: p}, and the raw control's."""
    if scenario == "plausible":
        p = {k: max(TAU_SIZE, x / n) for k, (x, n) in cnt.items()}
        return p, p
    if scenario == "predictive":
        p = {k: rng.beta(x + 0.5, n - x + 0.5) for k, (x, n) in cnt.items()}
        pr = {k: rng.beta(x + 0.5, n - x + 0.5) for k, (x, n) in cnt_raw.items()}
        return p, pr
    lo = 0.932 if scenario == "design" else 0.950
    p = {
        k: (lo if EDGES[k] >= 20 and EDGES[k + 1] <= 40 else 0.950)
        for k in range(len(EDGES) - 1)
    }
    return p, p


def simulate(
    D, scenario, sims, scale=1.0, seed=20261210, pool_null=S.POOL_NULL, R=None
):
    """R: {cell: replicates} overriding d7cells R (then `scale` multiplies it)."""
    rng = np.random.default_rng(seed)
    gated = D[D["cell"].isin(C.GATED)]
    groups = {
        key: (g["c_lab"].to_numpy(float), counts(g, "cov"), counts(g, "cov_raw"))
        for key, g in gated.groupby(["cell", "est"])
    }
    res = {
        F: {"pass": 0, "family": 0, "selected": 0, "band": 0.0, "raw_fail": 0}
        for F in C.CANDIDATES
    }
    res[None] = {"selected": 0}
    for _ in range(sims):
        data, data_raw = {}, {}
        for (cell, est), (c_all, cnt, cnt_raw) in groups.items():
            r = round((R or {}).get(cell, C.BY_NAME[cell]["R"]) * scale)
            c_lab = rng.choice(c_all, size=r, replace=True)
            p, pr = coverage_fn(scenario, cnt, cnt_raw, rng)
            b = bin_of(c_lab)
            pv = np.array([p[k] for k in range(len(EDGES) - 1)])[b]
            prv = np.array([pr[k] for k in range(len(EDGES) - 1)])[b]
            data[(cell, est)] = (c_lab, rng.random(r) < pv)
            data_raw[(cell, est)] = (c_lab, rng.random(r) < prv)
        outcome = {}
        for F in C.CANDIDATES:
            d = {k: (c, cov, c >= F) for k, (c, cov) in data.items()}
            j = S.judge(d, F, pool_null)
            outcome[F] = {"outcome": j["outcome"]}
            res[F]["pass"] += j["outcome"] == "pass"
            res[F]["band"] += sum(
                ((c >= F) & (c < 2 * F)).sum() for c, _ in data.values()
            )
            if scenario == "predictive":
                dr = {k: (c, cov, c >= F) for k, (c, cov) in data_raw.items()}
                res[F]["raw_fail"] += S.judge(dr, F, pool_null)["outcome"] == "fail"
        sel = S.select(outcome)
        res[sel]["selected"] += 1
        for F in C.CANDIDATES:
            res[F]["family"] += all(
                outcome[G]["outcome"] == "pass" for G in C.CANDIDATES if G >= F
            )
    return res


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--sims", type=int, default=400)
    p.add_argument("--cache")
    p.add_argument(
        "--scale", type=float, default=1.0, help="multiply every gated R (sizing)"
    )
    p.add_argument("--pool-null", type=float, default=S.POOL_NULL)
    p.add_argument("--true", type=float, default=TRUE_F, help="the plausible true F*")
    p.add_argument("--size", action="store_true", help="the R grid of the sizing rule")
    a = p.parse_args(argv)
    D = d5_rows(a.cache)
    print(f"D5 rows: {len(D)} ATT/ATC fits over {D['cell'].nunique()} cells")
    print(f"rule 2' null {a.pool_null}; plausible true candidate F* = {a.true:g}")
    if a.size:
        size(D, a)
        return
    print(
        "\nD5 per gated cell: R, share of c_lab in [20, 40), and coverage there (corrected, raw)"
    )
    for (cell, est), g in D[D["cell"].isin(C.GATED)].groupby(["cell", "est"]):
        m = (g["c_lab"] >= 20) & (g["c_lab"] < 40)
        print(
            f"  {cell:16s} {est} D5 n {len(g):5d} D7 R {C.BY_NAME[cell]['R']:6d} share {m.mean():.3f} "
            f"cov {g['cov'][m].mean():.4f} raw {g['cov_raw'][m].mean():.4f}"
        )
    print("\nD5 pooled point coverage per candidate band (the gated cells)")
    G = D[D["cell"].isin(C.GATED)]
    for F in C.CANDIDATES:
        parts = []
        for bd, m in S.band_masks(G["c_lab"].to_numpy(float), F).items():
            parts.append(f"{bd} {G['cov'].to_numpy()[m].mean():.4f} (n {int(m.sum())})")
        print(f"  F_att {F:4g}: " + "; ".join(parts))
    for scenario in ("predictive", "plausible", "design", "null"):
        res = simulate(D, scenario, a.sims, a.scale, pool_null=a.pool_null)
        tag = " (stress test)" if scenario == "design" else ""
        print(f"\nscenario {scenario}{tag} ({a.sims} simulations, R x {a.scale:g})")
        for F in C.CANDIDATES:
            r = res[F]
            extra = (
                f" P(raw control fails) {r['raw_fail'] / a.sims:.3f}"
                if scenario == "predictive"
                else ""
            )
            print(
                f"  F_att {F:4g}: P(pass) {r['pass'] / a.sims:.3f} P(family pass) "
                f"{r['family'] / a.sims:.3f} P(selected) {r['selected'] / a.sims:.3f} "
                f"E[pooled [F,2F) fits] {r['band'] / a.sims:7.0f}{extra}"
            )
        print(f"  none passes (rule 6'): {res[None]['selected'] / a.sims:.3f}")


def size(D, a, top=6000):
    """The project's R rule: the smallest multiple of 400, BASE_R, from which P(family pass at F*)
    in the plausible scenario stays >= 0.95 at every larger base on the grid up to `top`; every
    gated cell runs BASE_R times its weight (d7cells.GATED_W). The family pass is not monotone in
    R (a pooled band that crosses POOL_MIN stands alone first with few fits), so the smallest R
    that reaches 0.95 once is not the rule."""
    print(f"weights: {C.GATED_W}")
    grid = {}
    for base in range(400, top + 1, 400):
        R = {c: base * C.GATED_W[c] for c in C.GATED}
        res = simulate(D, "plausible", a.sims, pool_null=a.pool_null, R=R)
        grid[base] = res[a.true]["family"] / a.sims
        print(f"  base R {base:5d}: P(family pass at {a.true:g}) {grid[base]:.3f}")
    need = None
    for base in sorted(grid, reverse=True):
        if grid[base] < 0.95:
            break
        need = base
    print(f"  the rule's base R: {need}")
    return need


if __name__ == "__main__":
    main()
