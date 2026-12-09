"""C3: categorical encoding edge cases: generated-name collisions, constant categorical, binary string covariate."""
import numpy as np, pandas as pd
from _common import law, fit, run
from cleverly import PointTreatment, CausalStudy
from sklearn.linear_model import LinearRegression
df = law(); rng = np.random.default_rng(2)
lv = np.array(["a", "b"])[rng.integers(0, 2, len(df))]
def adj(*extra): return PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4") + extra)
d = df.assign(C=lv, **{"C__b": rng.normal(size=len(df))})
run("generated name C__b collides with a real column", lambda: (lambda s: (s.data.covariate_names if hasattr(s.data,'covariate_names') else None, s.data.covariates.shape))(CausalStudy(d, design=adj("C", "C__b"))))
run("constant string covariate", lambda: fit(df.assign(C="x"), design=adj("C")).to_frame()["psi"].tolist())
run("constant numeric covariate (compare)", lambda: fit(df.assign(C=1.0), design=adj("C")).to_frame()["psi"].tolist())
run("string covariate equal to W1>0 (duplicate after encoding)", lambda: fit(df.assign(C=np.where(df.W1 > 0, "p", "n"), D=(df.W1 > 0).astype(float)), design=adj("C", "D")).to_frame()["psi"].tolist())
s = CausalStudy(df.assign(C=lv), design=adj("C"))
print("attrs:", [a for a in dir(s.data) if 'name' in a or 'encod' in a])
