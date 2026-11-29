# Review 5 (plan rev 5), T13 part (b). Rev 5 cites r4rev_t13.py's 4 of 300 seeds for a "BRR ATE
# fit" witness. That search is unweighted (weights np.ones). This repeats it with survey weights
# (PSU-level lognormal, sd 0.6), the same 62 units, step_bound=0.01, and reports the hits and
# whether each hit converged. Run from the cleverly-tmle checkout:
#   python r5rev_t13w.py 300
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.fluctuation.iterative import solve_fluctuation, InitialFit
from cleverly.fluctuation.submodel import mean_submodel
from cleverly.fluctuation._score import StopContext

seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 300
n, J = 600, 62
for weighted in (False, True):
    hits, conv = [], []
    for s in range(seeds):
        rng = np.random.default_rng(s)
        units = np.repeat(np.arange(J), int(np.ceil(n / J)))[:n]
        w1 = rng.normal(size=n) + rng.normal(size=J)[units] * 0.5
        a = rng.binomial(1, 1 / (1 + np.exp(-0.4 * w1)))
        y = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * w1 + 0.5 * a - 0.2))))
        wt = np.exp(rng.normal(0, 0.6, size=J))[units] if weighted else np.ones(n)
        wt = wt / wt.mean()
        g = LogisticRegression().fit(w1[:, None], a, sample_weight=wt).predict_proba(w1[:, None])[:, 1]
        q = LogisticRegression(C=0.05).fit(np.c_[w1, a], y, sample_weight=wt)
        qa = {lv: q.predict_proba(np.c_[w1, np.full(n, lv)])[:, 1] for lv in (0.0, 1.0)}
        init = InitialFit(q.predict_proba(np.c_[w1, a])[:, 1], qa)
        fl = solve_fluctuation(y.astype(float), init, mean_submodel(a.astype(float), g), wt,
                               stopping="scaled_var", stop=StopContext(units=units, span=1.0),
                               warn=False, step_bound=0.01)
        r = np.asarray(fl.score) / np.asarray(fl.thresholds)
        if np.all(np.abs(r) >= 0.9) and np.sign(r[0]) != np.sign(r[1]):
            hits.append(s); conv.append(bool(fl.converged))
    print(f"weighted={weighted}: opposite-sign hits {len(hits)}/{seeds} seeds {hits} converged {conv}")
