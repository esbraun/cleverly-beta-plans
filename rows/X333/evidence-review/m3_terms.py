"""M3, second part: every coefficient, with a control that drops as many replicates at random.
python m3_terms.py n p reps seed0 (admitted samples only, fold targeting, B=200)"""
import sys
import m3
from m3 import *
TRUE = {"i": None, "a": 1.0, "V": 0.5, "a:V": 1.0}   # arm effect 1 + V, main effect of V 0.5


def one(seed):
    f = frame(50_000 + seed, n, p); ok = passes(folds(n, seed), f.V.to_numpy() == 1, f.A.to_numpy())
    if not ok or f.V.sum() < 2: return []
    flags.clear()
    r = TMLE(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), n_folds=5, random_state=seed, simultaneous=False,
             targeting_scheme="fold", q_bounds=(-10., 25.), n_bootstrap=B, n_jobs=1, **axis("identity")).fit(f, outcome="Y", treatment="A", covariates=["V", "W"]).single()
    g = np.array(flags); rnd = np.zeros(B, bool); rnd[np.random.default_rng(seed).choice(B, g.sum(), False)] = True; out = []
    if g.sum() < 2: return []
    for name, e in r.estimates.items():
        t = TRUE[name[4:-1]]
        if t is None: continue
        d = r.bootstrap.draws[name]; row = [name, int(g.sum()), not e.bootstrap.withheld]
        for keep in (g, rnd, np.ones(B, bool)): lo, hi = np.quantile(d[keep], [.025, .975]); row.append(float(lo <= t <= hi))
        out.append(row)
    return out
if __name__ == "__main__":
    with Pool(4) as pool: rows = [x for r in pool.imap_unordered(one, range(s0, s0 + reps)) for x in r]
    d = pd.DataFrame(rows, columns="term kept shown R2 random all".split()); d.to_csv(f"m3_terms_{n}_{p}.csv", index=False)
    for q, s in (("all", d), ("shown", d[d.shown])):
        print(q); print(s.groupby("term").agg(fits=("R2", "size"), kept=("kept", "mean"), R2=("R2", "mean"), random=("random", "mean"), all=("all", "mean")).round(3))
