"""PR 2 diagnosis: fresh paired draws of the missing_quadratic cell (throwaway seeds).

Fits the declared missing_quadratic learner at n = 2,000 on throwaway seeds
(sample seed 3,100,000,000 + 2r, fold seed 3,100,000,000 + 2r + 1), reads the package's own shipped interval
(``estimate.ci``, ``interval_scale``) beside the identity normal interval, and the per-draw truth
from the study harness.  Run from a fix3-pr2 worktree with PYTHONPATH=<wt>/src:<wt>.

    python learned_rule_fresh.py <draws> <jobs> <out.csv>
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import stats

BASE = 3_100_000_000


def one(r: int) -> dict:
    from tests.studies import _learned_rule_arms_law as law

    frame = law.draw(2_000, BASE + 2 * r)
    fitted = law.measured(frame, law.outcome_learner("missing_quadratic"), BASE + 2 * r + 1)
    est = fitted.result.estimates[law.ESTIMAND]
    low, high = est.ci
    return {
        "r": r,
        "estimate": float(est.psi),
        "std_error": float(est.std_error),
        "truth": float(fitted.truth.truth),
        "scale": est.interval_scale,
        "bounds": str(est.bounds),
        "inference": str(est.inference),
        "ci_low": float(low),
        "ci_high": float(high),
    }


def main() -> None:
    draws, jobs, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    rows = Parallel(n_jobs=jobs, batch_size=8)(delayed(one)(r) for r in range(draws))
    frame = pd.DataFrame(rows)
    frame.to_csv(out, index=False)
    z = stats.norm.ppf(0.975)
    p, se, t = frame["estimate"], frame["std_error"], frame["truth"]
    cov_id = (p - z * se <= t) & (t <= p + z * se)
    cov_sh = (frame["ci_low"] <= t) & (t <= frame["ci_high"])
    print("scales", frame["scale"].value_counts().to_dict(), "bounds",
          frame["bounds"].unique(), "inference", frame["inference"].unique())
    print(f"draws {len(frame)} identity {cov_id.mean():.4f} shipped {cov_sh.mean():.4f}")
    print("shipped-only", int((cov_sh & ~cov_id).sum()), "identity-only",
          int((cov_id & ~cov_sh).sum()))
    err = p - t
    print("bias/sd", err.mean() / err.std(ddof=1), "se ratio", se.mean() / err.std(ddof=1),
          "skew(err/se)", stats.skew(err / se))


if __name__ == "__main__":
    main()
