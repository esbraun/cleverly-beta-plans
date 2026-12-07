"""X166 p05b: the three p05 cases whose frames were built wrong, rebuilt correctly."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd
from _common import COLS, attempt, fit, frame
from cleverly.datasets import make_longitudinal

base, _ = frame(600, 0)


def case(label, data, cols=None):
    for kind in ("gcomp", "ipw", "gformula"):
        r, w = attempt(f"{label} [{kind}]", lambda: fit(kind, data, cols=cols))
        if not isinstance(r, Exception):
            f = r.to_frame()
            print(f"  {label} [{kind}]: psi={np.round(f['psi'].to_numpy(dtype=float), 4)} "
                  f"se={np.round(f['std_err'].to_numpy(dtype=float), 4) if 'std_err' in f else 'NO std_err COLUMN: ' + str(list(f.columns))} warns={sorted(set(w))}")


d = base.copy(); d.loc[d["Y"].notna(), "Y"] = 0.0; case("all-zero observed outcome", d)
d = base.copy(); d.loc[d["Y"].notna(), "Y"] = 1.0; case("all-one observed outcome", d)
d = base.copy()
for a in ("A1", "A2"):
    d[a] = d[a].map({0.0: False, 1.0: True}).astype("boolean")
case("nullable boolean treatment, int regimens", d)
unc, _ = make_longitudinal(n=600, seed=0, censoring=False)
case("no censoring (censoring=False), no censoring columns", unc, cols={k: v for k, v in COLS.items() if k != "censoring"})
