"""PR 2 diagnosis: learned-rule-arms conservative_coverage/missing_quadratic__declared.

Run from a worktree of fix3-pr2 with PYTHONPATH=<wt>/src:<wt>.  No refit: reads the committed
property rows and the committed interval-audit.parquet, recomputes both intervals by hand.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit, logit

from tests.studies.evidence import interval_audit as audit
from tests.studies.evidence.manifest import read_rows

ART = "tests/canonical/learned_rule_arms/"
CELL = "missing_quadratic__declared"
Z = stats.norm.ppf(0.975)


def cp(k: int, n: int, level: float = 0.99) -> tuple[float, float]:
    a = 1 - level
    lo = stats.beta.ppf(a / 2, k, n - k + 1) if k > 0 else 0.0
    hi = stats.beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0
    return float(lo), float(hi)


def main() -> None:
    record = audit.record_for("learned-rule-arms")
    print("alpha", record.margins.alpha, "floor", record.margins.calibration_coverage)

    # 1. Join and recomputation by hand.
    rows = read_rows(ART + "property-replicates.parquet")
    print("cells in property-replicates:", sorted(rows["cell"].unique()))
    pos = rows.loc[(rows["property"] == "conservative_coverage") & (rows["cell"] == CELL)]
    pos = pos.sort_values("replicate").reset_index(drop=True)
    print("rows", len(pos), "replicates unique", pos["replicate"].nunique(),
          "range", pos["replicate"].min(), pos["replicate"].max(), "role", pos["role"].unique())
    raw = read_rows(ART + audit.AUDIT_FILE)
    raw = raw.loc[raw["cell"] == CELL].sort_values("replicate").reset_index(drop=True)
    print("audit rows", len(raw), "scale", raw["scale"].unique(), "trigger",
          raw["trigger"].fillna("").unique())
    assert (raw["replicate"].to_numpy() == pos["replicate"].to_numpy()).all()

    p, se, t = (pos[c].to_numpy(float) for c in ("estimate", "std_error", "truth"))
    print("estimate range", p.min(), p.max(), "truth range", t.min(), t.max())
    id_lo, id_hi = p - Z * se, p + Z * se
    cov_id = (id_lo <= t) & (t <= id_hi)
    half = Z * se / (p * (1 - p))
    lg_lo, lg_hi = expit(logit(p) - half), expit(logit(p) + half)
    cov_lg = (lg_lo <= t) & (t <= lg_hi)
    print("committed covered == identity-normal by hand:",
          bool((cov_id.astype(int) == pos["covered"].to_numpy()).all()))
    print("audit covered_shipped == logit by hand:",
          bool((cov_lg.astype(int) == raw["covered_shipped"].to_numpy()).all()))
    for name, c in (("identity", cov_id), ("logit", cov_lg)):
        k = int(c.sum())
        print(f"{name}: covered {k}/1200 = {k/1200:.4f}  99% CP {cp(k, 1200)}")

    # 2. The fits that flip.
    err = p - t
    zerr = err / se
    gain = cov_lg & ~cov_id
    lose = cov_id & ~cov_lg
    print("flips: logit gains", int(gain.sum()), "logit loses", int(lose.sum()))
    cols = ["replicate", "estimate", "truth", "std_error"]
    show = pos.loc[gain | lose, cols].copy()
    show["err/se"] = zerr[gain | lose]
    show["id"] = cov_id[gain | lose].astype(int)
    show["logit"] = cov_lg[gain | lose].astype(int)
    show["lg_lo"] = lg_lo[gain | lose]
    show["lg_hi"] = lg_hi[gain | lose]
    print(show.to_string(index=False, float_format=lambda v: f"{v:.5f}"))
    miss_id_low = int(((t < id_lo)).sum())
    miss_id_high = int(((t > id_hi)).sum())
    miss_lg_low = int(((t < lg_lo)).sum())
    miss_lg_high = int(((t > lg_hi)).sum())
    print("identity misses: truth below interval", miss_id_low, "above", miss_id_high)
    print("logit misses:    truth below interval", miss_lg_low, "above", miss_lg_high)
    print("error/SE: mean", zerr.mean(), "sd", zerr.std(ddof=1))
    print("bias", err.mean(), "bias/sd(err)", err.mean() / err.std(ddof=1),
          "sd(err)", err.std(ddof=1), "mean se", se.mean(), "se ratio (mean se / sd err)",
          se.mean() / err.std(ddof=1))
    # Asymmetry of the logit map at p ~ 0.72: the interval shifts toward 0.5.
    shift = (lg_lo + lg_hi) / 2 - p
    print("logit interval midpoint shift (mean, in SE units):", (shift / se).mean())
    print("logit lower-end distance / identity (mean):", ((p - lg_lo) / (p - id_lo)).mean(),
          "upper:", ((lg_hi - p) / (id_hi - p)).mean())

    # 3. Analytic expected coverage of each interval at the cell's bias and SE.
    # Model: estimate ~ N(t + b, s_err^2), SE fixed at its mean (and conditional on draw, with
    # the observed SEs).  Integrate exactly in one dimension over the estimate.
    b, s_err, s_hat, tbar = err.mean(), err.std(ddof=1), se.mean(), t.mean()

    def coverage_id(b_, s_, sh, tt):
        return stats.norm.cdf((Z * sh - b_) / s_) - stats.norm.cdf((-Z * sh - b_) / s_)

    def coverage_lg(b_, s_, sh, tt, m=200001):
        x = tt + b_ + s_ * np.linspace(-9, 9, m)
        w = stats.norm.pdf(np.linspace(-9, 9, m))
        h = Z * sh / (x * (1 - x))
        lo, hi = expit(logit(x) - h), expit(logit(x) + h)
        c = (lo <= tt) & (tt <= hi)
        return float(np.trapezoid(w * c, np.linspace(-9, 9, m)))

    print(f"inputs: truth {tbar:.4f} bias {b:.6f} sd(err) {s_err:.6f} mean SE {s_hat:.6f}")
    for label, bb in (("bias=observed", b), ("bias=0", 0.0), ("bias=-2*obs", 2 * b)):
        ci, cl = coverage_id(bb, s_err, s_hat, tbar), coverage_lg(bb, s_err, s_hat, tbar)
        print(f"{label:14s} identity {ci:.5f} logit {cl:.5f} diff {cl - ci:+.5f}")
    # Per-replicate exact expectation using each row's SE and truth (SE ratio taken as observed).
    pid = np.mean([coverage_id(b, s_err, s, tt) for s, tt in zip(se, t)])
    plg = np.mean([coverage_lg(b, s_err, s, tt, m=20001) for s, tt in zip(se, t)])
    print(f"per-row SE/truth: identity {pid:.5f} logit {plg:.5f} diff {plg - pid:+.5f}")
    # Expected number of discordant fits: P(exactly one interval covers).
    x = np.linspace(-9, 9, 200001)
    est = tbar + b + s_err * x
    h = Z * s_hat / (est * (1 - est))
    clg = (expit(logit(est) - h) <= tbar) & (tbar <= expit(logit(est) + h))
    cid = (est - Z * s_hat <= tbar) & (tbar <= est + Z * s_hat)
    w = stats.norm.pdf(x)
    pg = float(np.trapezoid(w * (clg & ~cid), x))
    pl = float(np.trapezoid(w * (cid & ~clg), x))
    print(f"P(logit only) {pg:.5f} -> {1200*pg:.2f} fits;  P(identity only) {pl:.5f} -> "
          f"{1200*pl:.2f} fits")
    # Chance of a net loss of >= 3 fits from discordance alone (Skellam approx via multinomial).
    rng = np.random.default_rng(20261113)
    sims = rng.multinomial(1200, [pg, pl, 1 - pg - pl], size=200_000)
    net = sims[:, 1] - sims[:, 0]
    print("P(net loss >= 3) under the model:", float((net >= 3).mean()),
          " P(net loss >= 1):", float((net >= 1).mean()))

    # 4. Pass probabilities at the design's coverage readings.
    for c in (0.9515, 0.9500, 0.9450, 0.9400, 0.9375):
        ks = np.arange(0, 1201)
        ok = np.array([cp(int(k), 1200)[0] >= 0.92 for k in ks])
        print(f"pass prob at true coverage {c}: {stats.binom.pmf(ks, 1200, c)[ok].sum():.4f}")
    kmin = min(k for k in range(1201) if cp(k, 1200)[0] >= 0.92)
    print("smallest passing count", kmin, kmin / 1200)

    # 5. Finite-sample-red condition: SE-ratio bootstrap 99% interval and oracle-SD coverage.
    rng = np.random.default_rng(7)
    boots = []
    for _ in range(4000):
        i = rng.integers(0, 1200, 1200)
        boots.append(se[i].mean() / err[i].std(ddof=1))
    print("SE ratio", se.mean() / err.std(ddof=1), "99% bootstrap",
          np.quantile(boots, [0.005, 0.995]))
    oracle = pos["oracle_se"].to_numpy(float)
    cov_or = np.abs(err) <= Z * oracle
    k = int(cov_or.sum())
    print("oracle-SE coverage", k / 1200, cp(k, 1200))
    cov_sd = np.abs(err - 0) <= Z * s_err
    k = int(cov_sd.sum())
    print("empirical-SD coverage", k / 1200, cp(k, 1200))

    # 6. Same audit comparison on the sibling cells (declared and drop_w1).
    full = audit.read(record)
    for cell, g in full.groupby("cell"):
        cid_ = g["covered_committed"].to_numpy().astype(bool)
        clg_ = g["covered_shipped"].to_numpy().astype(bool)
        print(f"{cell}: identity {cid_.mean():.4f} logit {clg_.mean():.4f} "
              f"gains {int((clg_ & ~cid_).sum())} "
              f"losses {int((cid_ & ~clg_).sum())}")


if __name__ == "__main__":
    main()
