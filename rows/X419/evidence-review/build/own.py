"""X419 build review: the warning against a brute-force reading of the saved fit, on random fits."""
import warnings, re, itertools, numpy as np, pandas as pd, cleverly
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.dummy import DummyClassifier as D
from cleverly.estimators import TMLE
class Z(ClassifierMixin, BaseEstimator):
    """Arm shares, with arm z at 0 where the noise column is under cut, and only for training sets picked by salt."""
    def __init__(self, z=1, cut=.5, salt=0, both=False): self.z=z; self.cut=cut; self.salt=salt; self.both=both
    def fit(self, X, y, sample_weight=None):
        self.classes_, c = np.unique(y, return_counts=True); self.p = c/c.sum()
        self.on = self.salt == 0 or int(abs(np.asarray(X)[:, 0].sum())*1e6) % self.salt == 0; return self
    def predict_proba(self, X):
        X = np.asarray(X); P = np.tile(self.p, (len(X), 1))
        if self.on: P[X[:, 1] < self.cut, self.z % P.shape[1]] = 0; P /= P.sum(1, keepdims=True)
        return P
import collections; why = collections.Counter(); n_warn = n_partial = n_silent = bad = refused = 0
for i in range(130):
    r = np.random.default_rng([77, i]); n = 240; K = r.integers(2, 4)
    s = (r.random(n) < .5)*1; x = r.normal(size=n); a = r.integers(0, K, n); y = (r.random(n) < .5)*1.
    w = r.choice([0., 1., 2.5], n, p=[.2, .5, .3]); S = bool(r.integers(2)); W = bool(r.integers(2)); mode = r.choice(["in", "pool", "fold", "cv"])
    if mode == "fold": S = False
    reps = 1 if mode == "in" else int(r.integers(1, 4))
    d = pd.DataFrame(dict(X=x, S=s, A=np.array(list("pqr"))[a], Y=y, W=w))
    kw = dict(cross_fit=mode != "in"); 
    if mode != "in": kw.update(n_folds=5, repeats=reps)
    if mode == "fold": kw["targeting_scheme"] = "fold"
    if mode == "cv": kw["cv_evaluation"] = True
    est = TMLE(outcome_learner=D(), estimands=("ate",), random_state=i, treatment_learner=Z(int(r.integers(3)), r.choice([.5, 2.]), int(r.choice([0, 2, 3]))), **kw)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try: f = est.fit(d, outcome="Y", treatment="A", covariates=["X", "S"], **(dict(strata=["S"]) if S else {}), **(dict(weights="W") if W else {})).single()
        except Exception as e: refused += 1; why[type(e).__name__+" "+mode+str(S)+str(W)+" "+str(e)[:90]] += 1; continue
    msg = [str(v.message) for v in seen if str(v.message).startswith("The fitted probability of arm")]
    use = w > 0 if W else np.ones(n, bool); want = []; total = 0; per = {}
    for ri, rep in enumerate(f.repeats):
        nu = rep.nuisance; g = nu.propensity.values
        fs = [t for _, t in nu.folds] if mode in ("fold", "cv") else [np.arange(n)]
        for fi, t in enumerate(fs):
            for c in (list(dict.fromkeys(f.data.strata.tolist())) and [int(s[f.data.strata == q][0]) for q in range(2)] if S else [None]):
                m = np.zeros(n, bool); m[t] = True; m &= use
                if c is not None: m &= s == c
                if not m.any(): continue
                total += 1
                for k in range(K):
                    if g[m, k].max() == 0:
                        lab = "pqr"[k]; pl = (f", repeat {ri+1}" if reps > 1 else "") + (f", fold {fi+1}" if len(fs) > 1 else "") + ("" if c is None else f", stratum S={c}")
                        want.append((lab, m.sum(), pl)); per[lab] = per.get(lab, 0)+1
    lines = []
    for lab, c, pl in want:
        q = (lab, use.sum(), "") if per[lab] == total else (lab, c, pl)
        if q not in lines or per[lab] != total: lines.append(q)
    exp = [f"The fitted probability of arm {l} is zero on all {c} positive-weight rows{p}." for l, c, p in lines]
    got = re.findall(r"The fitted probability of arm .*?\.(?= )", msg[0]) if msg else []
    ok = got == exp and len(msg) == (1 if exp else 0); bad += not ok
    n_warn += bool(exp); n_partial += bool(exp) and any(per[l] != total for l in per); n_silent += not exp
    if not ok: print(i, mode, S, W, got, exp)
print(cleverly.__file__, "fits warned", n_warn, "of them partial", n_partial, "silent", n_silent, "refused", refused, "mismatch", bad)

print(why.most_common(8))
