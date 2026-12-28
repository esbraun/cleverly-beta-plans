"""M4: DR-TMLE and per-arm C-TMLE on three arms, default scheme, rare rows in the third arm only and in every arm. Change to the rare value."""
from checklib import *
from cleverly.estimators import CTMLE, DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear, Modifiers
from cleverly.learners import GLM
C = {"TMLE": (TMLE, {}), "DRTMLE": (DRTMLE, {}), "CTMLE per arm": (CTMLE, dict(strategy="oat", oat_design="per_arm"))}
for name, (cls, kw) in C.items():
    for where in ("third arm", "every arm"):
        out = []
        for lo, hi in ((0, 1), (1, 0), (37.2, 41.9), (-1.1, 2.3)):
            r = np.random.default_rng(3); n = 600; a = r.integers(0, 3, n); w = r.normal(size=n); v = np.zeros(n)
            v[r.choice(np.flatnonzero(a == 2) if where == "third arm" else n, 24 if where == "third arm" else 60, False)] = 1
            f = pd.DataFrame(dict(Y=5 + w + (a == 1) * (1 + w) + r.normal(size=n), A=a, V=lo + (hi - lo) * v, W=w))
            e = last(cls(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier() if name != "CTMLE per arm" else GLM(), n_folds=5, random_state=0, simultaneous=False, q_bounds=(-10., 25.),
                  effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), "difference", treatment=1, reference=0), **kw).fit(f, outcome="Y", treatment="A", covariates=["V", "W"]).single())
            out.append("%.5f (%.3f)" % (e.psi * (hi - lo), e.plugin_std_error * abs(hi - lo)))
        print(name, "| rare rows in", where, "|", out, flush=True)
