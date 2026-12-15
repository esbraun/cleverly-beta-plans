import sys, hashlib, dataclasses, warnings, os
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
import cleverly
from cleverly.sensitivity import covariate_balance
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
from cleverly.datasets import make_binary_outcome, make_multi_arm
MUT = os.environ.get("MUT")
if MUT:
    import cleverly.sensitivity.balance as B
    orig = B._refill
    if MUT == "nocentre":
        def bad(columns, rows, centre):
            def r(out): B._fill_table(columns, rows, out)
            return r
        B._refill = bad
def bits(v):
    if isinstance(v, (float, np.floating)): return np.float64(v).tobytes().hex()
    if isinstance(v, np.ndarray): return (v.dtype.str, v.shape, np.ascontiguousarray(v).tobytes().hex())
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return [bits(getattr(v, f.name)) for f in dataclasses.fields(v)]
    if isinstance(v, dict): return {str(k): bits(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [bits(x) for x in v]
    return repr(v)
def q(f):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); return f()
def lg(): return LogisticRegression(max_iter=1000)
def est(e=("ate",)): return TMLE(outcome_learner=lg(), treatment_learner=lg(), n_folds=3, simultaneous=False, estimands=e, random_state=0)
fits = {}
fr = make_binary_outcome(n=600, seed=3)[0]
rng = np.random.default_rng(0)
fr["site"] = rng.choice(["north", "south", "west"], len(fr)); R = (rng.random(len(fr)) < .85).astype(int)
fr["R"] = R; fr.loc[R == 0, "A"] = np.nan
fits["missing+cat"] = q(lambda: TMLE(outcome_learner=lg(), treatment_learner=lg(), cross_fit=False, estimands=("ate",), random_state=0).fit(fr, outcome="Y", treatment="A", treatment_delta="R").single())
fr2 = make_binary_outcome(n=600, seed=4)[0]; fr2["team"] = np.arange(600) // 5
fits["cluster"] = q(lambda: est().fit(fr2, outcome="Y", treatment="A", id="team").single())
ma = make_multi_arm(n=900, seed=5)[0]
from sklearn.linear_model import LinearRegression
for e in ("ate", "att", "atc"):
    fits["3arm-" + e] = q(lambda: TMLE(outcome_learner=LinearRegression(), treatment_learner=lg(), q_bounds=(-30.0, 30.0), n_folds=3, estimands=(e,), random_state=0).fit(ma, outcome="Y", treatment="A").single())
big = make_multi_arm(n=12000, seed=6)[0]
fits["3arm-big"] = q(lambda: TMLE(outcome_learner=LinearRegression(), treatment_learner=lg(), q_bounds=(-30.0, 30.0), n_folds=2, estimands=("ate",), random_state=0).fit(big, outcome="Y", treatment="A").single())
sys.path.insert(0, os.getcwd())
from tests.unit.test_balance_bands_designs import _replicate_fit, _case_control_fit
fits["replicate"] = q(_replicate_fit)
fits["cc-matched"] = q(lambda: _case_control_fit(True)); fits["cc"] = q(lambda: _case_control_fit(False))
from tests.unit import _riesz_kinds
fits["direct"] = q(_riesz_kinds.fit_direct_ate)

fw = make_binary_outcome(n=900, seed=7)[0]
fw["w"] = np.random.default_rng(7).uniform(0.3, 2.5, len(fw))
for e in ("ate", "att", "atc"):
    fits["2arm-w-" + e] = q(lambda: TMLE(outcome_learner=lg(), treatment_learner=lg(), n_folds=3, estimands=(e,), random_state=0).fit(fw, outcome="Y", treatment="A", weights="w").single())
mw = make_multi_arm(n=900, seed=8)[0]
mw["w"] = np.random.default_rng(8).uniform(0.3, 2.5, len(mw))
for e in ("ate", "att"):
    fits["3arm-w-" + e] = q(lambda: TMLE(outcome_learner=LinearRegression(), treatment_learner=lg(), q_bounds=(-30.0, 30.0), n_folds=3, estimands=(e,), random_state=0).fit(mw, outcome="Y", treatment="A", weights="w").single())

for k, res in fits.items():
    before = res.data.covariates.copy()
    for kw in ({}, {"draws": 0}, {"functions": {"f": lambda f: f[f.columns[0]] * 2.0 + 1.0}}):
        try:
            t = q(lambda: covariate_balance(res, random_state=1, **kw))
            d = hashlib.sha256(repr(bits(t)).encode()).hexdigest()[:16]; ref = t.reference
        except Exception as e:
            d = "ERR " + type(e).__name__ + str(e)[:50]; ref = None
        print(k, list(kw), d, ref)
    assert np.array_equal(before, res.data.covariates)
