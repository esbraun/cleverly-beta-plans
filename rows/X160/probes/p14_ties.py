"""T10, T14: ties take the block average (row order cannot move a value), tie_share and
tied_cut are reported, and a continuous score with atoms reads experimental."""
import warnings

import numpy as np

from _tc import curve, effect_of, tc_frame

warnings.filterwarnings("ignore")
f = tc_frame(2000, 7)
GRID = dict(grid=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0], groups=0)


def show(label, frame, column="S", **kw):
    c = curve(effect_of(frame), column, ("W1",), **GRID, **kw)
    t = c.to_frame()
    ar = t[t.quantity.isin(["autoc", "qini"])]
    print(f"   areas: {dict(zip(ar.quantity, ar.status))}")
    t = t[t.quantity == "toc"].set_index("q")
    print(f"{label}: status {sorted(set(t.status))}; tied_cut {t.tied_cut.sum()}/{len(t)}; "
          f"tie_share {np.round(t.tie_share.values[:4], 3).tolist()}")
    print("   reasons:", sorted({r[:110] for r in t.status_reason if r}))
    return t


a = show("continuous S", f)
g = f.copy(); g["S"] = g.S.round(1)
b = show("S rounded to 0.1 (21 atoms)", g)
perm = np.random.default_rng(0).permutation(len(g))
b2 = show("same, rows permuted", g.iloc[perm].reset_index(drop=True))
print("rows permuted max |diff| estimate:", float(np.abs(b.estimate - b2.estimate).max()),
      "std_error:", float(np.abs(b.std_error - b2.std_error).max()))
i1 = show("atoms, in sample", g, cross_fit=False)
i2 = show("atoms, in sample, rows permuted", g.iloc[perm].reset_index(drop=True), cross_fit=False)
print("in sample: rows permuted max |diff| estimate (block average => rounding):", float(np.abs(i1.estimate - i2.estimate).max()))
g3 = g.copy(); g3["S"] = g3.S + 1e-9 * np.arange(len(g3))
b3 = show("same, ties broken by row order", g3)
print("row-order tie break moves TOC by up to", float(np.abs(b.estimate - b3.estimate).max()))
h = f.copy(); h["S"] = (h.W1 > 0).astype(float)
show("binary score W1>0", h)
k = f.copy(); k["S"] = np.where(f.W1 > 0.6, f.W1, 0.0)
show("continuous with one 80% atom at 0", k)
