"""Small learned-rule fits that may run at the merge base and fail with the pair fits (B2, M2).

Run with PYTHONPATH=<checkout>/src:<checkout>. Prints one line per fit.
"""
import sys, warnings, traceback
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.tree import DecisionTreeRegressor
from scipy.special import expit
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule, Static

def frame(n, seed, binary=True, pa=.5, arms=2, clusters=None):
    r = np.random.default_rng(seed)
    w1, w2 = r.uniform(-1, 1, n), r.binomial(1, .5, n).astype(float)
    a = r.binomial(1, pa, n).astype(float) if arms == 2 else r.choice(arms, n, p=[(1-pa)/(arms-1)]*(arms-1)+[pa]).astype(float)
    y = r.binomial(1, expit(.2 + .5*w1 + a*w1)).astype(float) if binary else np.clip(1 + w1 + a*w1 + r.normal(size=n), -8, 10)
    d = pd.DataFrame(dict(W1=w1, W2=w2, A=a, Y=y))
    if clusters: d["c"] = np.arange(n) % clusters
    return d

def rule(kind):
    if kind == "plug": return LearnedRule()
    if kind == "blip": return LearnedRule(loss="blip", learner=LinearRegression())
    if kind == "blip-tree": return LearnedRule(loss="blip", learner=DecisionTreeRegressor(max_depth=2, random_state=0))
    if kind == "class": return LearnedRule(loss="weighted_classification", learner=LogisticRegression())
    from cleverly.bases import Modifiers
    return LearnedRule(loss="ep", modifiers=Modifiers(["W1"], domains={"W1": (-1.0, 1.0)}))

def run(d, kind, V, **kw):
    binary = set(np.unique(d.Y)) <= {0., 1.}
    s = dict(learned_rule=rule(kind), outcome_learner=LogisticRegression() if binary else LinearRegression(),
             treatment_learner=LogisticRegression(), n_folds=V, simultaneous=False, random_state=0, cross_fit=True, cv_evaluation=True)
    if not binary: s["q_bounds"] = (-8.0, 10.0)
    s.update(kw)
    f = TMLE(**s).fit(d, outcome="Y", treatment="A", covariates=["W1", "W2"], **({"id": "c"} if "c" in d else {}))
    return f.single()

def attempt(tag, d, kind, V, **kw):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            r = run(d, kind, V, **kw)
            e = r["ey_learned_rule[learned rule]"]
            f = getattr(e, "folds", None)
            out = f"ok {e.psi:.4f} {e.std_error:.4f} [{e.ci[0]:.4f},{e.ci[1]:.4f}] term={'-' if f is None else format(f.added, '.2e')}"
        except Exception as x:
            tb = traceback.extract_tb(x.__traceback__)
            out = f"FAIL {type(x).__name__}: {str(x)[:110]} @ {tb[-1].filename.split('/')[-1]}:{tb[-1].lineno}"
        if any("leaves out the covariance" in str(w.message) for w in seen):
            out += " | fallback: " + [str(w.message) for w in seen if "leaves out the covariance" in str(w.message)][0][60:200]
    print(tag, "|", out, flush=True)

if __name__ == "__main__":
    kinds = ["plug", "blip", "blip-tree", "class", "ep"]
    for kind in kinds:
        for binary in (True, False):
            for n, V in ((24, 3), (27, 3), (29, 3), (30, 3), (40, 3), (40, 5), (60, 3)):
                for seed in range(3):
                    attempt(f"{kind} bin={binary} n={n} V={V} s={seed}", frame(n, seed, binary), kind, V)
    for kind in kinds:
        for cv in (True, False):
            for c, V in ((3, 3), (4, 3), (4, 4), (5, 3), (5, 5), (6, 3), (6, 5), (8, 5), (12, 10)):
                attempt(f"clusters {kind} cv={cv} c={c} V={V}", frame(300, 1, False, clusters=c), kind, V, cv_evaluation=cv)
    for kind in kinds:
        for n, pa, V in ((200, .02, 5), (200, .03, 3), (300, .02, 5), (300, .02, 10), (100, .05, 5)):
            for arms in (2, 3):
                for seed in range(4):
                    attempt(f"rare {kind} arms={arms} n={n} pa={pa} V={V} s={seed}", frame(n, seed, False, pa, arms), kind, V)
