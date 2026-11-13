"""Post-run probe: confirm the run's red readings on 3,000 disjoint draws per law.

Exploratory, not a declared run. Each draw uses seed 2**40 + offset + r, above every 32-bit
stream_seed of the declared run, so disjoint from it. The fits and the rule columns are the
study's own (fit_group, rule_columns). Run from the cleverly-tmle root:

    python <this file> <out.csv> <group label> <R>
"""
import sys, os, warnings
import numpy as np, pandas as pd
sys.path.insert(0, os.getcwd())
from tests.studies import small_sample_wald as S

OFFSET = {"ho_sparse_treat": 2_000_000, "ho_hurdle": 3_000_000, "lognormal06": 4_000_000,
          "student": 5_000_000}


def one(label, r):
    group = S.GROUP_BY_LABEL[label]
    seed = 2**40 + OFFSET[label] + r
    frame = S.sample(group.law, group.n, seed)
    truth = S.truths(group.law)
    try:
        fits = S.fit_group(group, frame)
    except Exception as exc:  # noqa: BLE001
        return [dict(label=label, r=r, err=repr(exc)[:100])]
    rows = []
    names = {c.estimand for c in group.cells} | ({"ey[1]", "ey[0]", "ate"} if group.law == "h1" else set())
    for est_name in sorted(names):
        est = fits["main"][est_name]
        cols = S.rule_columns(frame, est_name, est, group.family)
        rows.append(dict(label=label, r=r, estimand=est_name, truth=float(truth[est_name]),
                         psi=float(est.psi), se=float(est.plugin_std_error),
                         **{k: cols[k] for k in ("nu", "kish", "bound_low", "bound_high",
                                                 "rule_lower", "rule_upper", "withheld")}))
    return rows


if __name__ == "__main__":
    out, label, R = sys.argv[1], sys.argv[2], int(sys.argv[3])
    start = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    warnings.simplefilter("ignore")
    from joblib import Parallel, delayed
    for lo in range(start, R, 250):
        res = Parallel(n_jobs=4)(delayed(one)(label, r) for r in range(lo, min(lo + 250, R)))
        pd.DataFrame([x for rows in res for x in rows]).to_csv(out, mode="a", header=not os.path.exists(out), index=False)
        print("done", min(lo + 250, R), flush=True)
