"""T14: the targeting curve is invariant to row order, index labels and column names; the
score's scale (monotone transform) cannot move it; relabelling the arms flips the sign."""
import warnings

import numpy as np

from _tc import curve, effect_of, tc_frame

warnings.filterwarnings("ignore")
f = tc_frame(2000, 11)


def toc(frame, column="S", modifiers=("W1", "R"), adjustment=("W1", "W2", "R"), cf=("W1",), **kw):
    c = curve(effect_of(frame, adjustment=adjustment, modifiers=modifiers), column, cf, **kw)
    t = c.to_frame()
    if not hasattr(t, "set_index"):
        t = t.to_pandas()
    return t.set_index(["quantity", "q"])[["estimate", "std_error"]], c


base, cb = toc(f)
rows = []
def cmp(label, other):
    d = (base - other).abs().max()
    rows.append((label, d.estimate, d.std_error))

perm = np.random.default_rng(1).permutation(len(f))
b_in, _ = toc(f, cross_fit=False)
d = (b_in - toc(f.iloc[perm].reset_index(drop=True), cross_fit=False)[0]).abs().max()
rows.append(("rows permuted, cross_fit=False (folds cannot move)", d.estimate, d.std_error))
cmp("rows permuted", toc(f.iloc[perm].reset_index(drop=True))[0])
cmp("rows permuted, index kept", toc(f.iloc[perm])[0])
g = f.copy(); g.index = [f"r{i}" for i in range(len(g))]
cmp("string index", toc(g)[0])
g = f.rename(columns={"W1": "age", "S": "score"})
cmp("renamed columns", toc(g, "score", modifiers=("age", "R"), adjustment=("age", "W2", "R"), cf=("age",))[0])
g = f.copy(); g["S"] = np.exp(3 * g.S)
cmp("monotone transform exp(3S)", toc(g)[0])
g = f[list(reversed(f.columns))]
cmp("columns reversed", toc(g)[0])
try:
    import polars as pl
    cmp("polars", toc(pl.from_pandas(f))[0])
except Exception as exc:  # noqa: BLE001
    rows.append(("polars", type(exc).__name__, str(exc)[:80]))
g = f.copy(); g["A"] = 1 - g.A
fl, cf_ = toc(g, q_bounds=None) if False else toc(g)
d = (base.estimate + fl.estimate).abs().max()
rows.append(("arms relabelled: |TOC + TOC_flipped|", d, (base.std_error - fl.std_error).abs().max()))
print("| variant | max diff estimate | max diff SE |\n| --- | --- | --- |")
for r in rows:
    print(f"| {r[0]} | {r[1]:.2e} | {r[2]:.2e} |" if isinstance(r[1], float) else f"| {r[0]} | {r[1]} | {r[2]} |")
print("ate base", cb.ate, "flipped", cf_.ate)
