import sys, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
import proto
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.msm import MSM
def thin(rng, n, k, law):
    if law not in (4, 6, 7, 9): return rng.permutation(n)[:k]
    sizes = (10, 8, 8, 8, 6) if law == 4 else (10,)*(8 if law == 9 else 6)
    g = rng.permutation(n//10)[:len(sizes)]; return np.concatenate([10*a+rng.permutation(10)[:m] for a, m in zip(g, sizes)])
def draw(rng, law, k, clustered, binary):
    n = 2000; m = 10; c = np.repeat(np.arange(n//m), m)
    W = rng.normal(size=n); V = np.zeros(n, int); V[thin(rng, n, k, law)] = 1
    u = .5*rng.normal(size=n//m)[c] if clustered else 0
    if law != 2: A = rng.integers(0, 2, n); X = 0
    else:  # law 2: confounded treatment, uneven arms, continuous second modifier
        X = rng.normal(size=n); A = rng.binomial(1, 1/(1+np.exp(.6-.5*W)))
    if law in (7, 8): A = rng.binomial(1, .4, n)  # 7, 8: the study's binary law, six whole clusters or random rows
    lin = W+A+(V*(1+.5*A))+.3*X*(law == 2)*(1+A)+u
    if law in (7, 8): Y = rng.binomial(1, 1/(1+np.exp(-(.4*W+A*(.3+.3*V)-.2+u)))).astype(float)
    elif binary: Y = rng.binomial(1, 1/(1+np.exp(-(.6*W+.4*A-.4)))).astype(float)
    else: Y = lin+rng.normal(size=n)
    d = pd.DataFrame(dict(Y=Y, A=A, W=W, V=V)); 
    if law == 2: d["X"] = X
    if clustered: d["id"] = c
    if law in (3, 5): d["w"] = np.exp((.75 if law == 3 else .5)*rng.normal(size=n))
    return d
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
G1 = [.5]  # the known propensity
class KnownG(ClassifierMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None): self.classes_ = np.array([0, 1]); return self
    def predict_proba(self, X): return np.tile([1-G1[0], G1[0]], (len(X), 1))
    def predict(self, X): return np.zeros(len(X))
from cleverly.longitudinal import LTMLE, BlipProjection
def draw2(rng, law, k, clustered, binary):
    n = 2000; m = 10; c = np.repeat(np.arange(n//m), m); W = rng.normal(size=n); u = .5*rng.normal(size=n//m)[c] if clustered else 0
    V = np.zeros(n); V[thin(rng, n, k, law)] = 1.; A1 = rng.integers(0, 2, n); R = np.zeros(n); R[thin(rng, n, k, law)] = 1.
    L2 = .5*W+.4*A1+rng.normal(size=n); A2 = rng.integers(0, 2, n); Y = W+.5*L2+A1+A2*(1+.5*R)+V*A1+u+rng.normal(size=n)
    d = pd.DataFrame(dict(W=W, V=V, A1=A1, R=R, L2=L2, A2=A2, Y=Y))
    if clustered: d["id"] = c
    return d
def long_fit(d, kind, cf, clustered):
    kw = dict(outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=(KnownG() if cf==2 else GLM()), n_folds=1 if cf == 0 else 5, random_state=1, simultaneous=False, q_bounds=None if cf==0 else (-14., 18.))
    col = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W", "V"], time_varying=[[], ["R", "L2"]], **({"id": "id"} if clustered else {}))
    if kind == "blip": return BlipProjection([2], features={2: ["R"]}, **kw).fit(d, **col)
    D = {"n": 0., "a": 1., "b": 2.}
    ms = MSM(design=lambda l, h, f: np.column_stack([np.ones(len(f)), np.full(len(f), D[l]), np.asarray(f["V"]), D[l]*np.asarray(f["V"])]), terms=("1", "dur", "V", "dur:V"), weights=lambda l, h, f: np.ones(len(f)), design_kind="known", weights_kind="known")
    return LTMLE({"n": [0, 0], "a": [1, 0], "b": [1, 1]}, msm=ms, **kw).fit(d, **col)
def main(seed, reps, law, k, clustered, binary, cf, kind):
    rng = np.random.default_rng([319, seed, law, k, clustered, binary, cf]); rows = []; bad = 0
    if law in (7, 8): G1[0] = .4
    for r in range(reps):
        d = draw(rng, law, k, clustered, binary) if kind in ('em','msm','lr') else draw2(rng, law, k, clustered, binary); cov = ["W", "V"]+(["X"] if law == 2 else []); mod = ["V"]+(["X"] if law == 2 else [])
        est = dict(effect_modification=EffectModification(Linear(mod), Modifiers(mod), "difference")) if kind == "em" else dict(effect_modification=EffectModification(Linear(mod), Modifiers(mod), "log_ratio")) if kind == "lr" else dict(msm=MSM.linear(modifiers=["V"])) 
        try: f = long_fit(d, kind, cf, clustered) if kind in ('blip', 'lmsm') else TMLE(outcome_learner=GLM(), treatment_learner=(KnownG() if cf==2 else GLM()), cross_fit=bool(cf), random_state=1, simultaneous=False, q_bounds=(None if binary or not cf else (-12.,14.)), **est).fit(d, outcome="Y", treatment="A", covariates=cov, **({"id": "id"} if clustered else {}), **({"weights": "w"} if law in (3, 5) else {})).single()
        except Exception as e:
            bad += 1
            if bad == 1: print("ERR", repr(e)[:300])
            continue
        try:
            new = (proto.blip_rule if kind == 'blip' else proto.rule)(d["id"].to_numpy() if clustered else None)
        except np.linalg.LinAlgError: bad += 1; continue  # nofit: a cell empty in one arm
        for (nm, e), q in zip((f if kind == 'blip' else f.estimates).items(), new):
            try: lo, hi = e.ci
            except Exception: lo = hi = np.nan
            rows.append((r, nm, e.psi, float(e.variance)**.5, lo, hi, float(e.effective_df or np.inf), q["plain"], q["se"], q["alt"], q["d"], str(e.inference)))
    D = pd.DataFrame(rows, columns="r k psi se lo hi df plain se2 alt d st".split())
    D.to_parquet(f"out/{kind}_L{law}_k{k}_c{clustered}_b{binary}_x{cf}_{seed}.parquet"); return bad
if __name__ == "__main__":
    a = list(map(int, sys.argv[1:8])); print(sys.argv, main(*a, sys.argv[8]))
