"""L3, H2: the SDR primary's truth-gate necessity with the declared pairing key, all 13 cells,
and the PRIMARY_N rule at the replicate counts rev 2 can produce.

Plug-in = the pairing learner's sequential regression with no correction: cell means of the
carried value keyed on Y_{<t} (Y_1..Y_{t-1}) among the plan's followers through t, the
declared key.  Gap in EIF-SE units at n = 12,000.  Same construction as
x32b-design-review/probes/limits_extra.py item 4, extended to the contrasts.
"""
from __future__ import annotations

import io
import contextlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import sdr_limits as S
from tests.studies import ltmle_repeated_law as L

N = 12_000
yonly = lambda t: [f"Y{s}" for s in range(1, t)]


def plug(plan, h):
    carried = S.P[f"Y{h}"].to_numpy().astype(float)
    for t in range(h, 0, -1):
        cols = yonly(t); fol = L.followed_mask(S.P, plan, t)
        if not cols:
            carried = np.full(len(S.P), np.sum(S.w * fol * np.nan_to_num(carried)) / np.sum(S.w * fol))
        else:
            carried = S.cm(carried, fol, cols)
    return float(np.sum(S.w * carried))


rows = []
for h in (1, 2, 3):
    for plan in ("never", "always", L.RULE):
        if plan == L.RULE and h == 1:
            continue
        g = plug(plan, h) - L.BINARY.counterfactual(plan, h)
        rows.append((f"{plan}_t{h}", g / (L.BINARY.eif_sd(plan, h) / np.sqrt(N))))
    for plan in ("always", L.RULE):
        if plan == L.RULE and h == 1:
            continue
        g = (plug(plan, h) - plug("never", h)) - (L.BINARY.counterfactual(plan, h) - L.BINARY.counterfactual("never", h))
        rows.append((f"{plan}_vs_never_t{h}", g / (L.BINARY.eif_sd(plan, h, reference="never") / np.sqrt(N))))
print("plug-in gap of the pairing key Y_<t at n = 12,000 (EIF-SE):")
for label, g in rows:
    print(f"  {label}: {g:+.2f}{'  (necessity cell: |gap| > 0.25)' if abs(g) > 0.25 else ''}")
print("cells with |gap| > 0.25:", sum(abs(g) > 0.25 for _, g in rows), "of", len(rows))

# PRIMARY_N: expected unseen-cell fits over the run, both sides fit the same rows
P = L.BINARY.paths; p = P["p"].to_numpy(); masses = []
for plan in ("never", "always", L.RULE):
    for t in (2, 3):
        fol = L.followed_mask(P, plan, t)
        masses += list(P[fol].assign(p=p[fol]).groupby([f"Y{s}" for s in range(1, t)])["p"].sum().to_numpy())
masses = np.array(masses)
for R_ in (2400, 2800, 3600, 5200):
    out = []
    for n in (11_000, 12_000, 13_000, 24_000):
        e = R_ * (np.sum((1 - masses) ** n) + 5 * np.sum((1 - masses) ** (0.8 * n)))
        out.append(f"n {n}: {e:.4f}")
    print(f"R = {R_}: expected unseen-cell fits " + "; ".join(out))
