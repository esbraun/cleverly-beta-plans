"""R18 (C2): invariances of rank_exposures: frame column order, index, names, row order (in sample,
where folds do not depend on row order), pandas vs polars, candidate relabel {0,1}->{"a","b"}
(same), {0,1}->{1,0} (sign flips, p unchanged)."""

import warnings

import numpy as np
import polars as pl

from _common import exposures_frame, table, tmle
from cleverly import rank_exposures

warnings.simplefilter("ignore")
f = exposures_frame(n=500, m=3, seed=8, effects=[0.3, 0.0, 0.15])
KW = dict(outcome="Y", candidates=("X0", "X1", "X2"), covariates=("W1", "W2"))


def t(frame, **kw):
    a = dict(KW); a.update(kw)
    return table(rank_exposures(frame, estimator=tmle(cross_fit=False), **a)).sort_index()


ref = t(f)
def cmp(label, other, cols=("psi", "se", "p", "adj"), sign=None):
    d = {c: float(np.max(np.abs((other[c] * (sign if (sign is not None and c == "psi") else 1)).to_numpy() - ref[c].to_numpy()))) for c in cols}
    print(f"| {label} | " + " | ".join(f"{d[c]:.2e}" for c in cols) + " |")

print("| variant | psi | se | p | adj |\n| --- | --- | --- | --- | --- |")
cmp("frame columns reversed", t(f[f.columns[::-1]]))
g = f.copy(); g.index = np.arange(len(g))[::-1] + 1000
cmp("index shuffled labels", t(g))
cmp("rows reversed", t(f.iloc[::-1]))
perm = np.random.default_rng(0).permutation(len(f))
cmp("rows permuted", t(f.iloc[perm]))
cmp("polars", t(pl.from_pandas(f)))
cmp("covariates order", t(f, covariates=("W2", "W1")))
g = f.rename(columns={"X0": "zz0", "W1": "aa"})
r = t(g, candidates=("zz0", "X1", "X2"), covariates=("aa", "W2")).rename(index={"zz0": "X0"}).sort_index()
cmp("renamed columns", r)
g = f.copy(); g["X0"] = np.where(g.X0 == 1, "b", "a")
cmp("X0 relabelled a/b", t(g))
g = f.copy(); g["X0"] = 1 - g.X0
r = t(g); sign = np.where(r.index == "X0", -1.0, 1.0)
cmp("X0 flipped (psi sign-corrected)", r.assign(psi=r.psi * sign))
g = f.copy(); g["X0"] = g.X0.astype("float32")
cmp("X0 float32", t(g))
g = f.copy(); g["X0"] = g.X0.astype("category")
cmp("X0 category", t(g))
