import sys
import warnings
from pathlib import Path
from time import process_time
from unittest.mock import patch
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from scipy.stats import binom
from sklearn.tree import DecisionTreeClassifier
from repro import TMLE, _ix, _lr, missingness_tilt
from repair import trial, _hidden, original


def slope(*args, **kw):
    linear, _ = original(*args, **kw)
    return linear, linear

R = 4000
cells = ("ordinary", "few", "multi", "slope")


def draw(j, i, smoke):
    seed = np.random.SeedSequence([399826519, 247, 1 if smoke else 2, j+1, i+1])
    rng = np.random.default_rng(seed)
    n = 2000
    multi = j == 2
    prob = np.array([.5, .25, .25] if multi else [.75, .25])
    w = rng.choice(len(prob), n, p=prob)
    a = rng.binomial(1, .4, n)
    q = np.full((2, len(prob)), .05)
    pi = np.full_like(q, .9)
    q[1, 1:] = .22
    pi[1, 1:] = .65 if j == 0 else .01
    d = rng.binomial(1, pi[a, w])
    y = np.where(d, rng.binomial(1, q[a, w]), np.nan)
    frame = pd.DataFrame(dict(A=a, W=w, R=d, Y=y))
    means = (pi*q+(1-pi)*expit(logit(q)+2)) @ prob
    obs = means @ [.6, .4]
    targets = dict(par=obs-means[0], paf=1-means[0]/obs)
    m = int(d[(a == 1) & (w > 0)].sum())
    events = int(np.nansum(y[(a == 1) & (w > 0)]))
    state = int(seed.generate_state(1)[0])
    with warnings.catch_warnings(record=True) as seen:
        f = TMLE(outcome_learner=DecisionTreeClassifier(max_depth=3, random_state=state)
                 if multi else _ix(), treatment_learner=_lr(), missingness_learner=_ix(),
                 cross_fit=multi, n_folds=5, simultaneous=False, random_state=state,
                 estimands=("par", "paf")).fit(frame, delta="R", treatment="A",
                 outcome="Y", covariates=["W"]).single()
        if not smoke or not hasattr(_hidden, "withhold_tilt"):
            with patch.object(_hidden, "observed_variance", slope if j == 3 else original):
                t = missingness_tilt(f, [2.]).to_frame()
            assert "few_responders" not in set(t.interval_status)
        elif j == 3:
            with patch.object(_hidden, "withhold_tilt", return_value=False):
                t = missingness_tilt(f, [2.]).to_frame()
        else:
            t = trial(f, [2.])
    rows = []
    for x in t.itertuples():
        v = targets[x.estimand]
        rows.append(dict(cell=j, i=i, target=x.estimand, m=m, events=events, truth=v, psi=x.psi,
                         se=x.std_err, lo=x.ci_lower, hi=x.ci_upper,
                         cover=int(x.ci_lower <= v <= x.ci_upper),
                         warnings="|".join(sorted({w.category.__name__ for w in seen}))))
    return rows


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "smoke":
        for j in range(4):
            start = process_time()
            rows = [r for i in range(10) for r in draw(j, i, True)]
            assert len(rows) == 20 and np.isfinite([r["se"] for r in rows]).all()
            print(cells[j], round(process_time()-start, 3), flush=True)
        k = int(binom.ppf(.995, R, .92))+1
        print(k, binom.sf(k-1, R, .95), binom.cdf(k-1, R, .905))
    elif mode == "run":
        out = Path(sys.argv[2])
        s = int(sys.argv[3])
        assert 1 <= s <= 8
        for j in range(4):
            for b in range(s-1, R//50, 8):
                p = out/f"{j}-{b}.csv"
                if p.exists():
                    continue
                rows = [r for i in range(50*b, 50*b+50) for r in draw(j, i, False)]
                pd.DataFrame(rows).to_csv(p.with_suffix(".tmp"), index=False)
                p.with_suffix(".tmp").replace(p)
                print(j, b, flush=True)
    elif mode == "merge":
        files = [p for d in sys.argv[2:] for p in Path(d).glob("*.csv")]
        df = pd.concat([pd.read_csv(p) for p in files])
        keys = ["cell", "i", "target"]
        assert sorted(map(tuple, df[keys].values)) == [
            (j, i, t) for j in range(4) for i in range(R) for t in ("paf", "par")]
        df.sort_values(keys).to_parquet("rows.parquet", index=False)
        hits = df.groupby(["cell", "target"]).cover.sum()
        print(hits)
        assert np.isfinite(df[["se", "lo", "hi"]]).all().all()
        assert (hits.loc[[0, 1]] >= 3724).all() and hits.loc[3, "par"] < 3724
    else:
        raise ValueError(mode)
