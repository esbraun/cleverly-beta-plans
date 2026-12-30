"""X353 sup.py stay law. Run with batch name, seed start, count, p, q, h, bound, optional n."""

import csv, sys, warnings, time
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.longitudinal.sequential import boundary_cells
from cleverly.interventions import Stochastic


def one(seed, p=0.003, q=0.2, h=0.4, bound=0.001, n=2000, engine="hazard"):
    rng = np.random.default_rng([seed, 7])
    n = int(n)
    d = {"W": rng.binomial(1, 0.5, n).astype(float)}
    a = rng.binomial(1, p, n)
    alive = np.ones(n, bool)
    counts = []
    policy = [
        Stochastic(
            lambda x: np.tile([1 - q, q], (len(x), 1)), "q", density_kind="known"
        )
    ]
    for t in (1, 2, 3):
        if t > 1:
            a = np.where(rng.random(n) < 0.1, 1 - a, a)
            policy.append(
                Stochastic(
                    lambda x, k=t: np.column_stack(
                        [1.0 - x[f"A{k - 1}"], 1.0 * x[f"A{k - 1}"]]
                    ),
                    f"s{t}",
                    density_kind="known",
                )
            )
        c = rng.random(n) > 0.03
        y = rng.random(n) < np.where(a == 1, h, 0.1)
        d[f"A{t}"] = np.where(alive, a, np.nan)
        d[f"C{t}"] = np.where(alive, c, np.nan)
        alive &= c
        d[f"Y{t}"] = np.where(alive, y, np.nan)
        followers = alive & (a == 1)
        if t > 1:
            followers &= prior
        prior = followers
        counts.append(followers.sum())
        alive &= ~y
    learners = {
        k + "_learner": LogisticRegression(C=1e6, max_iter=2000)
        for k in ("outcome", "treatment", "censoring")
    }
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        from cleverly.longitudinal import SDR, IPSI
        from cleverly.interventions import Incremental
        from sklearn.linear_model import LinearRegression

        method = {"sdr": SDR, "ipsi": IPSI}.get(engine, LTMLE)
        if engine == "ipsi":
            policy[0] = Incremental(q * (1 - p) / (p * (1 - q)))
        if method is LTMLE:
            learners.update(targeting="iterative", survival_model=engine)
        if engine != "hazard":
            learners.update(pseudo_learner=LinearRegression())
        r = method(
            {"stay": DynamicRegimen("stay", tuple(policy)), "never": 0},
            reference="never",
            n_folds=1,
            simultaneous=False,
            random_state=0,
            **learners,
            **({"g_bounds": bound} if bound else {}),
        ).fit(
            pd.DataFrame(d),
            treatment=["A1", "A2", "A3"],
            outcome=["Y1", "Y2", "Y3"],
            censoring=["C1", "C2", "C3"],
            baseline=["W"],
        )
    out = []
    for t in (1, 2, 3):
        key = f"stay @ t={t}"
        e = r.estimates[f"risk_regimen[{key}]"]
        f = r.fits[key]
        lo, hi = e.ci if e.supplies_inference else (np.nan, np.nan)
        truth = q * (1 - (1 - h) ** t) + (1 - q) * (1 - 0.9**t)
        out.append(
            dict(
                seed=seed,
                t=t,
                m=counts[t - 1],
                kish=f.effective_n,
                cells=len(boundary_cells(f)),
                label=e.support.label,
                psi=e.psi,
                truth=truth,
                lo=lo,
                hi=hi,
                hit=int(lo <= truth <= hi),
                wald=int(
                    e.supplies_inference
                    and abs(e.psi - truth) <= 1.959964 * e.std_error
                ),
                warnings=len(w),
                cpu=time.process_time(),
            )
        )
    return out, r, w


if __name__ == "__main__":
    name, start, size, *args = sys.argv[1:]
    path = Path(__file__).with_name(name + ".csv")
    done = set(pd.read_csv(path).seed) if path.exists() else set()
    for i in range(int(start), int(start) + int(size)):
        if i in done:
            continue
        try:
            rows, r, w = one(i, *map(float, args))
        except Exception as err:
            print(i, type(err).__name__, str(err)[:130], flush=True)
            continue
        with path.open("a", newline="") as stream:
            if name not in ("rare", "confirm"):
                for row in rows:
                    row["alerts"] = "|".join(sorted({x.category.__name__ for x in w}))
            writer = csv.DictWriter(stream, rows[0], lineterminator="\n")
            if stream.tell() == 0:
                writer.writeheader()
            writer.writerows(rows)
        if i == int(start):
            print(rows, [str(x.message)[:120] for x in w], flush=True)
