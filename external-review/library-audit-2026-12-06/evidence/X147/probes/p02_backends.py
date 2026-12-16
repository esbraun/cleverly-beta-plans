"""C3: backends and dtypes on the study API. Every variant should give the pandas baseline's estimate exactly (deterministic learners, same folds)."""
import numpy as np, pandas as pd, polars as pl, pyarrow as pa
from _common import law, fit, run
from cleverly import ATE, PointTreatment

df = law()
base = fit(df).to_frame()["psi"].tolist()
print("baseline", base)
run("pandas copy", lambda: fit(df.copy()).to_frame()["psi"].tolist(), base)
run("polars", lambda: fit(pl.from_pandas(df)).to_frame()["psi"].to_list(), base)
run("pyarrow.Table", lambda: fit(pa.Table.from_pandas(df)).to_frame()["psi"].to_pylist(), base)
run("arrow-backed pandas", lambda: fit(df.convert_dtypes(dtype_backend="pyarrow")).to_frame()["psi"].tolist(), base)
run("numpy_nullable pandas", lambda: fit(df.convert_dtypes()).to_frame()["psi"].tolist(), base)
run("float32 covariates", lambda: fit(df.astype({f"W{j}": "float32" for j in range(1,5)})).to_frame()["psi"].tolist(), None)
d = df.copy(); d["A"] = d["A"].astype("Int64"); d["Y"] = d["Y"].astype("Int64")
run("Int64 A and Y", lambda: fit(d).to_frame()["psi"].tolist(), base)
d = df.copy(); d["A"] = d["A"].astype(bool)
run("bool A, ATE() default", lambda: fit(d).to_frame()["psi"].tolist(), base)
run("bool A, ATE(reference=False)", lambda: fit(d, estimand=ATE(reference=False)).to_frame()["psi"].tolist(), base)
d = df.copy(); d["A"] = d["A"].astype("boolean")
run("nullable boolean A", lambda: fit(d).to_frame()["psi"].tolist(), base)
d = df.copy(); d["Y"] = d["Y"].astype(bool)
run("bool Y", lambda: fit(d).to_frame()["psi"].tolist(), base)
d = df.copy(); d["A"] = np.where(d["A"] == 1, "trt", "ctl")
run("string A trt/ctl ATE(reference='ctl')", lambda: fit(d, estimand=ATE(reference="ctl")).to_frame()["psi"].tolist(), base)
run("string A, ATE() default", lambda: fit(d).to_frame()["psi"].tolist(), base)
d2 = d.copy(); d2["A"] = d2["A"].astype("category")
run("categorical A", lambda: fit(d2, estimand=ATE(reference="ctl")).to_frame()["psi"].tolist(), base)
d2 = d.copy(); d2["A"] = d2["A"].astype("string[pyarrow]")
run("arrow string A", lambda: fit(d2, estimand=ATE(reference="ctl")).to_frame()["psi"].tolist(), base)
run("polars string A", lambda: fit(pl.from_pandas(d), estimand=ATE(reference="ctl")).to_frame()["psi"].to_list(), base)
d = df.copy(); d["A"] = d["A"] + 1
run("A coded 1/2 ATE(reference=1)", lambda: fit(d, estimand=ATE(reference=1)).to_frame()["psi"].tolist(), base)
d = df.copy(); d["A"] = 1 - d["A"]
run("A relabeled 1-A, ATE(reference=1) (should equal base)", lambda: fit(d, estimand=ATE(reference=1)).to_frame()["psi"].tolist(), base)
run("ATE(treated=0, reference=1) on original (should be -base)", lambda: fit(df, estimand=ATE(treated=0, reference=1)).to_frame()["psi"].tolist(), [-x for x in base])
