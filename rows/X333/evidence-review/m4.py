"""M4: the routes. Fold betas on the log-ratio record; a fold of weight 0; C-TMLE and DR-TMLE on three arms; a changed level in retarget."""
from checklib import *
import inspect
from cleverly.estimators import CTMLE, DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear, Modifiers
from singular_fold import frame
from checklib import _project
F = folds(300, 0)
def go(cls=TMLE, f=None, scheme="fold", ax=None, cov=("V", "W"), fitkw=None, **kw):
    kw.setdefault("outcome_learner", LinearRegression()); kw.setdefault("treatment_learner", DummyClassifier())
    if scheme: kw["targeting_scheme"] = scheme
    return cls(n_folds=5, random_state=0, simultaneous=False, **ax, **kw).fit(f, outcome="Y", treatment="A", covariates=list(cov), **(fitkw or {}))
print("--- fold betas of an empty fold, log ratio, at two codings (a:V free value in the empty fold)")
for lo, hi in ((0, 1), (37.2, 41.9)):
    f = frame(0, 300, None, 6); f["V"] = 0.; f.loc[np.concatenate([t[:2] for t in F[1:]]), "V"] = 1.; f["V"] = lo + (hi - lo) * f["V"]
    tg_em = em.EffectModificationSet.project; em.EffectModificationSet.project = _project
    r = go(f=f, ax=axis("log_ratio"), q_bounds=(0., 20.)).single(); em.EffectModificationSet.project = tg_em
    print((lo, hi), [np.round(p.beta, 5).tolist() for p in r.fluctuations["effect_modification_ratio"].projection.folds][:2])
print("--- a fold of weight 0, shipped code")
f = frame(0, 300, None, 60); f["wt"] = 1.; f.loc[F[0], "wt"] = 0.
for name, qb in (("difference", (-10., 25.)), ("log_ratio", (0., 20.)), ("identity", (-10., 25.))):
    try: e = last(go(f=f, ax=axis(name), q_bounds=qb, fitkw=dict(weights="wt")).single()); print(name, e.psi, e.plugin_std_error)
    except Exception as x: print(name, type(x).__name__, str(x)[:150])
print("--- three arms, default scheme, rare rows only in the third arm")
for cls, kw in ((TMLE, {}), (DRTMLE, {}), (CTMLE, {})):
    out = []
    for lo, hi in ((0, 1), (1, 0), (37.2, 41.9), (-1.1, 2.3)):
        r = np.random.default_rng(3); n = 600; a = r.integers(0, 3, n); w = r.normal(size=n); v = np.zeros(n); v[r.choice(np.flatnonzero(a == 2), 24, False)] = 1
        f = pd.DataFrame(dict(Y=5 + w + (a == 1) * (1 + w) + r.normal(size=n), A=a, V=lo + (hi - lo) * v, W=w))
        ax = dict(effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), "difference", treatment=1, reference=0))
        try: e = last(go(cls, f, None, ax, q_bounds=(-10., 25.), **kw).single()); out.append("%.3f (%.3f)" % (e.psi * (hi - lo), e.plugin_std_error * abs(hi - lo)))
        except Exception as x: out.append(type(x).__name__ + ": " + str(x)[:160])
    print(cls.__name__, out)
print("--- signature", inspect.signature(CTMLE._repeat_draws))
