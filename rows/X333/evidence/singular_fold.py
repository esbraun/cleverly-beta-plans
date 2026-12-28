"""X333: what the whole-sample estimate does when one validation fold is singular.

The per-fold estimates of a singular fold are left out by patching `_fold_estimates`, which is
the plan's design in one line. Run: python singular_fold.py invariance | coverage
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
import sys, warnings
from multiprocessing import Pool
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.estimators import TMLE
from cleverly.exceptions import DataError
from cleverly.msm import MSM

warnings.filterwarnings("ignore")
_orig = TMLE._fold_estimates


def _patched(self, *a, **k):
    try:
        return _orig(self, *a, **k)
    except (np.linalg.LinAlgError, DataError):
        return {}


TMLE._fold_estimates = _patched


def design(a, x):
    one = np.ones(len(x["V"]))
    return np.column_stack([one, one * float(a), x["V"], float(a) * np.asarray(x["V"])])


def axis(name):
    if name in ("difference", "log_ratio"):
        return dict(effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), name))
    return dict(msm=MSM(design=design, terms=("i", "a", "V", "a:V"), link=name, design_kind="known"))


def frame(seed, n, p, k=None):
    r = np.random.default_rng(seed)
    v = np.zeros(n)
    if k is None:
        v = r.binomial(1, p, n).astype(float)
    else:
        v[r.choice(n, k, False)] = 1
    w = r.normal(size=n)
    a = r.binomial(1, 0.5, n)
    y = 5 + 0.5 * w + a * (1 + v) + 0.5 * v + r.normal(size=n)
    return pd.DataFrame(dict(Y=y, A=a, V=v, W=w))


def fit(f, scheme, seed, g=None, **kw):
    extra = {"q_bounds": (-10.0, 25.0) if kw.get("effect_modification") is None or kw["effect_modification"].scale == "difference" else (0.0, 20.0)}
    return TMLE(outcome_learner=LinearRegression(), treatment_learner=g or LogisticRegression(C=np.inf),
                n_folds=5, random_state=seed, simultaneous=False, targeting_scheme=scheme, **extra,
                **kw).fit(f, outcome="Y", treatment="A", covariates=["V", "W"]).single()


def one(seed):
    f = frame(10_000 + seed, 300, 0.05)
    if f["V"].groupby(f["A"]).sum().min() < 2:
        return None
    out = [0]
    for scheme in ("fold", "pooled"):
        r = fit(f, scheme, seed, **axis("difference"))
        e = list(r.estimates.values())[-1]
        if scheme == "fold":
            out[0] = int(r.cv_targeting is None or not r.cv_targeting.fold_estimates)
        out += [e.psi, e.plugin_std_error]
    return out


if __name__ == "__main__":
    if sys.argv[1] == "invariance":
        for name in ("difference", "log_ratio", "identity", "log"):
            for seed in (0, 1):
                for lo, hi in ((0, 1), (1, 0), (37.2, 41.9), (-1.1, 2.3)):
                    f = frame(seed, 300, None, 6)
                    f["V"] = lo + (hi - lo) * f["V"]
                    try:
                        # A constant propensity: no learner depends on the coding, so the projection alone can.
                        res = fit(f, "fold", seed, g=DummyClassifier(), **axis(name))
                        e = list(res.estimates.values())[-1]
                        print(name, seed, (lo, hi), f"{e.psi*(hi-lo):.8f} {e.plugin_std_error*abs(hi-lo):.8f} {e.inference}", res.fluctuations[next(iter(res.fluctuations))].converged, flush=True)
                    except Exception as x:
                        print(name, seed, (lo, hi), type(x).__name__, str(x)[:120], flush=True)
    else:
        with Pool(4) as pool:
            rows = np.array([r for r in pool.map(one, range(int(sys.argv[2])), 20) if r])
        for flag, label in ((1, "a singular fold"), (0, "no singular fold")):
            s = rows[rows[:, 0] == flag]
            for j, scheme in ((1, "fold"), (3, "pooled")):
                z = np.abs(s[:, j] - 1) / s[:, j + 1]
                print(label, scheme, len(s), f"bias {np.mean(s[:,j]-1):+.4f} sd {np.std(s[:,j]):.4f} mean se {np.mean(s[:,j+1]):.4f} coverage {np.mean(z<1.96):.3f}")
