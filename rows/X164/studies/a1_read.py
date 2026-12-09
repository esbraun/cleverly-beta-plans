"""X164 alarm A1: read the declared gates by code.

Usage::

    python a1_read.py DIR [--self-test]

Reads every ``DIR/fits-n*.csv``, prints the cell table and the gates, and writes
``DIR/summary.csv`` and ``DIR/gates.json``. ``--self-test`` also runs the two detection
controls on the same files (each must flip its gate) and fails if either does not.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probes"))
import _law5  # noqa: E402

COVER_FLOOR = 0.935          # G1 alarm line and G2 floor
SE_BAND = (0.93, 1.07)       # guide/studies.md calibration band, 99% bootstrap interval
N_SMALL, N_LARGE = 2000, 32000
FAIL_LIMIT = 0.01            # failed replicates above 1% make a gate inconclusive
BOOT = 2000
BOOT_SEED = 314159


def se_ratio_interval(psi, se, rng):
    psi = np.asarray(psi); se = np.asarray(se); r = len(psi)
    idx = rng.integers(0, r, size=(BOOT, r))
    ratios = se[idx].mean(axis=1) / psi[idx].std(axis=1, ddof=1)
    return tuple(np.quantile(ratios, [0.005, 0.995]))


def summarise(d, truth):
    d = d[d.failed.astype(str).str.len() == 0].copy()
    d["truth"] = d.estimand.map(truth)
    d["cover"] = (d.lo <= d.truth) & (d.truth <= d.hi)
    rng = np.random.default_rng(BOOT_SEED)
    rows = []
    for key, g in d.groupby(["law", "n", "arm", "est", "estimand", "horizon"], sort=True):
        lo, hi = se_ratio_interval(g.psi, g.se, rng) if key[5] == 5 else (np.nan, np.nan)
        cov = g.cover.mean()
        rows.append(dict(zip(["law", "n", "arm", "est", "estimand", "horizon"], key), R=len(g),
                         coverage=cov, mcse=np.sqrt(cov * (1 - cov) / len(g)),
                         bias=(g.psi - g.truth).mean(), sd=g.psi.std(ddof=1), mean_se=g.se.mean(),
                         se_ratio=g.se.mean() / g.psi.std(ddof=1), se_ratio_lo=lo, se_ratio_hi=hi,
                         warned=g.warned.mean(),
                         cover_warned=g.cover[g.warned].mean() if g.warned.any() else np.nan,
                         cover_unwarned=g.cover[~g.warned].mean() if (~g.warned).any() else np.nan,
                         median_rel_sd=g.variance_rel_sd.median(),
                         mean_edgeworth=g.edgeworth_loss.mean()))
    return pd.DataFrame(rows)


def _nominal(cells):
    return bool(len(cells) == 6 and (cells.coverage >= COVER_FLOOR).all()
                and (cells.se_ratio_lo >= SE_BAND[0]).all()
                and (cells.se_ratio_hi <= SE_BAND[1]).all())


def gates(s, failed_frac):
    h5 = s[(s.horizon == 5) & (s.arm == "insample")]
    main = h5[h5.law == "law5"]
    small, large = main[main.n == N_SMALL], main[main.n == N_LARGE]
    out = {}
    out["G1_alarm_confirmed"] = bool(len(small) == 6 and (small.coverage <= COVER_FLOOR).any())
    out["G2_nominal_at_large_n"] = _nominal(large)
    out["G2_coverage_part"] = bool(len(large) == 6 and (large.coverage >= COVER_FLOOR).all())
    short = small[small.coverage <= COVER_FLOOR]
    out["W_warned_rate_on_short_cells"] = {r.estimand + " " + r.est: round(r.warned, 4)
                                           for r in short.itertuples()}
    cf = s[(s.horizon == 5) & (s.arm == "crossfit") & (s.n == N_SMALL) & (s.law == "law5")]
    out["C_crossfit_small_n_min_coverage"] = float(cf.coverage.min()) if len(cf) else None
    out["inconclusive"] = {str(k): v for k, v in failed_frac.items() if v > FAIL_LIMIT}
    return out


def load(directory):
    frames = [pd.read_csv(p) for p in sorted(Path(directory).glob("fits-*.csv"))]
    d = pd.concat(frames, ignore_index=True)
    if "failed" not in d:
        d["failed"] = ""
    d["law"] = d["law"].fillna("law5") if "law" in d else "law5"
    d["failed"] = d.failed.astype(object).fillna("").astype(str)
    return d


def failed_fraction(d):
    f = d.failed.astype(str).str.len() > 0
    reps = d.groupby(["law", "n"]).seed.nunique()
    bad = d[f].groupby(["law", "n"]).seed.nunique().reindex(reps.index, fill_value=0)
    return (bad / reps).to_dict()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    directory = argv[0]
    truth = _law5.truth()
    d = load(directory)
    s = summarise(d, truth)
    g = gates(s, failed_fraction(d))
    pd.set_option("display.width", 200)
    print(s[s.horizon == 5].round(4).to_string(index=False))
    print(json.dumps(g, indent=1))
    s.to_csv(Path(directory) / "summary.csv", index=False, float_format="%.10g")
    (Path(directory) / "gates.json").write_text(json.dumps(g, indent=1))
    if "--self-test" in argv:
        # Control 1: shrink every n = 32,000 in-sample interval and SE to 0.85 of its width.
        m = d.copy(); sel = (m.n == N_LARGE) & (m.arm == "insample")
        mid = m.psi
        m.loc[sel, "lo"] = mid[sel] - 0.85 * (mid[sel] - m.lo[sel])
        m.loc[sel, "hi"] = mid[sel] + 0.85 * (m.hi[sel] - mid[sel])
        m.loc[sel, "se"] = 0.85 * m.se[sel]
        g1 = gates(summarise(m, truth), {})
        # Control 2: shift the n = 2,000 horizon-5 truths by one mean SE of the cell.
        t2 = dict(truth)
        sm = s[(s.law == "law5") & (s.n == N_SMALL) & (s.horizon == 5) & (s.arm == "insample")
               & (s.est == "SDR")]
        for r in sm.itertuples():
            t2[r.estimand] = truth[r.estimand] + r.mean_se
        g2 = gates(summarise(d[(d.n == N_SMALL) & (d.law == "law5")], t2), {})
        ok = (not g1["G2_nominal_at_large_n"]) and g2["G1_alarm_confirmed"]
        print(f"self-test: shrink control flips G2: {not g1['G2_nominal_at_large_n']}; "
              f"truth-shift control fires G1: {g2['G1_alarm_confirmed']}")
        if not ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
