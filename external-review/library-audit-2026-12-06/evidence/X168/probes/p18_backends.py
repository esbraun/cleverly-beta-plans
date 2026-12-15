"""X168 probe 18: polars, pyarrow.Table and Arrow-backed pandas inputs; p > n; a wide frame of
noise covariates; a 1,000-level integer-coded category; nullable Int64 treatment."""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.datasets import make_point_survival
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=1000)
KW = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LR, censoring_learner=LR, cross_fit=False)
EST = RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(4,)); K = "ate_regimen[arm1 vs arm0 @ t=4]"
base, _ = make_point_survival(n=1500, seed=1, n_times=4)
D = dict(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4))
def go(label, fr, dkw=None):
    try:
        r = CausalStudy(fr, design=TimeToEvent(**{**D, **(dkw or {})})).estimate(EST, **KW)
        c = r.curve(); print(f"[{label}] psi={r[K].psi:.6f} curve type {type(c).__module__.split('.')[0]}")
    except Exception as exc:
        print(f"[{label}] {type(exc).__name__}: {str(exc)[:250]}")
go("pandas", base)
try:
    import polars as pl; go("polars", pl.from_pandas(base))
except ImportError: print("polars not installed")
import pyarrow as pa
go("pyarrow.Table", pa.Table.from_pandas(base, preserve_index=False))
go("arrow-backed pandas", base.convert_dtypes(dtype_backend="pyarrow"))
g = base.copy(); g["A"] = g["A"].astype("Int64"); go("Int64 treatment", g)
rng = np.random.default_rng(0)
small = base.iloc[:60].copy()
for j in range(80): small[f"X{j}"] = rng.standard_normal(len(small))
go("p > n (80 noise + 2 on 60 rows)", small, {"baseline": ("W1", "W2", *[f"X{j}" for j in range(80)])})
g = base.copy(); g["cat"] = rng.integers(0, 1000, len(g)).astype(float); go("1000-level integer code", g, {"baseline": ("W1", "W2", "cat")})
g = base.copy(); g["cat"] = pd.Categorical(rng.integers(0, 1000, len(g)).astype(str)); go("1000-level pandas categorical (strings)", g, {"baseline": ("W1", "W2", "cat")})
