"""X164 A1 diagnosis probe q05: does the horizon-5 ``never`` under-coverage come from the default
cumulative bound (0.01, 1.0)?

Refits in-sample LTMLE and SDR on the A1 law (``_law5``) at one n with the default ``g_bounds``
and with ``(1e-6, 1.0)`` (the bound never binds on this law: the smallest true cumulative
never-path probability is about 1e-5 * retention), on the same draws.  Also records, from the
true mechanism, the share of uncensored never-followers at t=5 whose true cumulative probability
is below 0.01 (where the default bound binds).

Usage: python q05_a1_gbounds.py --n 32000 --seeds 220000:220400 --out DIR [--folds K]
[--est LTMLE,SDR] [--jobs J]   (default: in-sample, both estimators)
"""
from __future__ import annotations

import argparse
import os
import sys
import warnings
from multiprocessing import Pool
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _law5  # noqa: E402

BOUNDS = {"default": None, "unbounded": (1e-6, 1.0)}


def true_never_cum(frame):
    w = frame["W"].to_numpy(); a_prev = np.zeros(len(frame)); cum = np.ones(len(frame))
    for t in range(1, 6):
        l = frame[f"L{t}"].to_numpy()
        g = np.clip(_law5.expit(-0.2 + 0.5 * l + 0.4 * a_prev - 0.3 * w), 0.1, 0.9)
        cum = cum * (1 - g) * _law5.expit(3 - 0.5 * l)
        a_prev = frame[f"A{t}"].to_numpy()
    follow = np.ones(len(frame), bool)
    for t in range(1, 6):
        follow &= (frame[f"A{t}"].to_numpy() == 0) & (frame[f"C{t}"].to_numpy() == 1)
    return cum[follow]


def fit_one(args):
    n, seed, folds, ests = args
    from sklearn.linear_model import LinearRegression, LogisticRegression

    from cleverly import Repeated
    from cleverly.longitudinal import LTMLE, SDR

    frame = _law5.draw(n, seed)
    cum = true_never_cum(frame)
    rows = []
    for est in [e for e in (LTMLE, SDR) if e.__name__ in ests]:
        for label, gb in BOUNDS.items():
            kw = {} if gb is None else {"g_bounds": gb}
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                r = est({"always": 1, "never": 0}, reference="never", n_folds=folds,
                        outcome_learner=LogisticRegression(max_iter=1000),
                        pseudo_learner=LinearRegression(),
                        treatment_learner=LogisticRegression(max_iter=1000),
                        censoring_learner=LogisticRegression(max_iter=1000),
                        random_state=seed, simultaneous=False, **kw).fit(
                    frame, outcome=Repeated([f"Y{t}" for t in range(1, 6)]), **_law5.roles())
            for name, e in r.estimates.items():
                if "@ t=5" in name:
                    rows.append(dict(n=n, seed=seed, folds=folds, est=est.__name__, bounds=label, estimand=name,
                                     psi=e.psi, se=e.std_error, lo=e.ci[0], hi=e.ci[1],
                                     followers=len(cum), share_below=float(np.mean(cum < 0.01)),
                                     max_weight=float(1 / cum.min()) if len(cum) else np.nan))
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=32000)
    p.add_argument("--seeds", default="220000:220400")
    p.add_argument("--out", required=True)
    p.add_argument("--folds", type=int, default=1)
    p.add_argument("--est", default="LTMLE,SDR")
    p.add_argument("--jobs", type=int, default=os.cpu_count())
    a = p.parse_args()
    first, stop = map(int, a.seeds.split(":"))
    out = Path(a.out); (out / "chunks").mkdir(parents=True, exist_ok=True)
    with Pool(a.jobs) as pool:
        for c0 in range(first, stop, 40):
            path = out / "chunks" / f"{c0}.csv"
            if path.exists():
                continue
            seeds = range(c0, min(c0 + 40, stop))
            d = pd.DataFrame([r for rs in pool.map(fit_one, [(a.n, s, a.folds, a.est.split(",")) for s in seeds]) for r in rs])
            d.to_csv(path.with_suffix(".tmp"), index=False, float_format="%.17g")
            path.with_suffix(".tmp").rename(path)
            print(f"chunk {c0} done", flush=True)
    d = pd.concat([pd.read_csv(q) for q in sorted((out / "chunks").glob("*.csv"))])
    d.to_csv(out / f"q05-n{a.n}.csv", index=False, float_format="%.17g")
    truth = _law5.truth()
    d["truth"] = d.estimand.map(truth)
    d["cover"] = (d.lo <= d.truth) & (d.truth <= d.hi)
    s = d.groupby(["estimand", "est", "bounds"]).agg(
        R=("psi", "size"), coverage=("cover", "mean"), bias=("psi", "mean"),
        sd=("psi", "std"), mean_se=("se", "mean"))
    s["bias"] -= s.index.get_level_values(0).map(truth).to_numpy()
    s["se_ratio"] = s.mean_se / s.sd
    print(s.to_string())
    print("followers", d.followers.mean(), "share below 0.01", d.share_below.mean(),
          "max weight median", d.max_weight.median())


if __name__ == "__main__":
    main()
