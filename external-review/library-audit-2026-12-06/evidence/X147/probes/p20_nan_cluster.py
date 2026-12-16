"""A missing cluster id on a numeric column is analyzed as one more cluster; the string path refuses it."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from _common import law, fit
from cleverly import PointTreatment, CausalStudy
df = law(n=2000, seed=4)
c = (np.arange(2000) % 200).astype(float)
design = PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4"), cluster="c")
for share in [0.0, 0.01, 0.3]:
    d = df.assign(c=c.copy()); d.loc[d.index[: int(share * 2000)], "c"] = np.nan
    s = CausalStudy(d, design=design)
    r = fit(d, design=design)
    print(f"NaN share {share}: clusters in container = {s.data.n_clusters}", r.to_frame()[["psi", "std_err", "support"]].values.tolist())
