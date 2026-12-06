"""P11: C3 input edge cases through the default tests (R = 5): string and boolean treatment labels,
a non-default index, float32 columns, dotted names, 1% treated, a tiny n, polars input, weights at
extremes; plus the subsample-ladder formula (P21) and the known-mechanism placebo (P13)."""
import warnings, importlib, math, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.validation import refute

def frame(n=600, seed=0, p_treat=None):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, 3))
    A = rng.binomial(1, p_treat, size=n) if p_treat else rng.binomial(1, 1 / (1 + np.exp(-0.5 * W[:, 0])))
    return pd.DataFrame({"W1": W[:, 0], "W2": W[:, 1], "W3": W[:, 2], "A": A, "Y": A + W[:, 0] + rng.normal(size=n)})

def run(label, df, design_kw=None, fit_kw=None, refute_kw=None):
    design_kw = design_kw or {}
    adj = design_kw.pop("adjustment", ("W1", "W2", "W3"))
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            fit = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj, **design_kw)).estimate(
                ATE(**(fit_kw or {}).pop("ate", {})), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=1, **(fit_kw or {}))
        except Exception as e:
            print(f"[{label}] fit: {type(e).__name__}: {str(e)[:160]}"); return
        n_fit_warn = len(caught)
        try:
            key = str(list(fit.to_frame()["estimand"])[0])
            r = refute(fit, estimand=key, n_replicates=5, random_state=2, **(refute_kw or {}))
            msg = "OK " + "; ".join(f"{t.name}:{t.statistic if t.statistic is None else round(t.statistic, 3)}" for t in r.tests)
            str(r.summary())
        except Exception as e:
            msg = f"{type(e).__name__}: {str(e)[:200]}"
    print(f"[{label}] {msg} | refute warnings: {len(caught) - n_fit_warn} {sorted(set(type(w.message).__name__ for w in caught[n_fit_warn:]))}")

base = frame()
run("baseline", base)
run("string labels", base.assign(A=np.where(base.A == 1, "trt", "ctrl")), fit_kw={"ate": dict(reference="ctrl")})
run("boolean treatment", base.assign(A=base.A.astype(bool)))
run("non-default index", base.set_axis(np.arange(len(base)) * 7 + 1000))
run("float32", base.astype({"W1": "float32", "W2": "float32", "Y": "float32"}))
run("dotted names", base.rename(columns={"W1": "lab.value", "W2": "W 2"}), design_kw={"adjustment": ("lab.value", "W 2", "W3")})
run("1% treated n=2000", frame(n=2000, p_treat=0.01))
run("n=30", frame(n=30))
run("n=25 subset only", frame(n=25), refute_kw={"tests": ("subset",)})
try:
    import polars as pl
    run("polars", pl.from_pandas(base))
except ImportError:
    print("[polars] not installed")
rng = np.random.default_rng(3)
run("weights extreme", base.assign(w=np.exp(rng.normal(scale=2.0, size=len(base)))), design_kw={"weights": "w"})

# P21: the learners() subsample ladder formula.
lad = importlib.import_module("cleverly.validation._subsample_ladder")
for n in (500, 799, 800, 1000, 2000, 10_000, 100_000):
    b = max(200, math.ceil(n ** (2 / 3)))
    want = (0.7, (b + 0.5) / n) if 4 * b <= n else (0.7,)
    print(f"n={n}: lib {lad.ladder_fractions(n)} | doc formula {want}")
