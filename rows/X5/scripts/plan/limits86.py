"""Plan rev 8.6 (copied from review 12): large-n TMLE limits of the robustness cells under rev 8.5's correctly specified u and v.

Rev 8.5 fits u and v (and, for IPSI, u-bar, Delta v, Delta s, q2) by per-arm least squares, with an
intercept, on the law's true pseudo-regressions (plan 5.3; `TruePseudoRegression`). The plan's
limits (final3.py, A.2) set a correct pseudo-regression to the exact conditional mean of its
pseudo-outcome. Where b or q is wrong that conditional mean is not a true pseudo-regression, so the
new class converges to its projection instead. This script replaces pop.cm for the pseudo-regression
keys by that projection on the grid and re-runs final3.py's cells.

Features, per arm a, at (w, a): 1, and for a' in (1, 0) the true u_a'(a, w) and v_a'(a, w) (no u
without Z), exactly true_pseudo_features of the study module. Key "w" (IPSI Delta s and q2, which
condition on W only): pooled least squares on 1, true Delta s(0, w), Delta s(1, w), q2(w).
R12_WFEATS=static instead uses, for the W-only fits, the static truths u_a'(a, w), v_a'(a, w) of
both arms as W-only features: their span does not contain the g-weighted Delta s and q2.
Usage, from rows/X5/scripts/plan:
  POP_STATIC_TILT=weighted F3_MODE=static python limits86.py <law> "<cells>"
"""
import os
import sys

sys.path.insert(0, os.getcwd())
import numpy as np  # noqa: E402

import pop  # noqa: E402

law_name, cells = sys.argv[1], sys.argv[2]
sys.argv = ["final3.py", law_name, cells]
import final3 as f3  # noqa: E402  (builds the law; its loop is under __main__)

L, nu0 = f3.L, f3.nu0
cm0 = pop.cm
B0, Q0, w = nu0["B"], nu0["Q"], L.widx
feats = []
for ap in (1, 0):
    if L.hasZ:
        feats.append(cm0(L, B0[:, ap, 1] - B0[:, ap, 0], "wa"))
        feats.append(cm0(L, sum(B0[:, ap, z] * pop.qz(Q0, z, ap)[w] for z in (0, 1)), "wa"))
    else:
        feats.append(cm0(L, B0[:, ap, 0], "wa"))
den = cm0(L, np.ones(len(L.p)), "wa") * 0  # shape (nw, 2)
for a in (0, 1):
    den[:, a] = np.bincount(L.widx[L.A == a], L.p[L.A == a], minlength=L.nw)
U0 = np.stack([sum(B0[:, a, z] * pop.qz(Q0, z, a)[w] for z in (0, 1)) for a in (0, 1)], 1)
wfeats = [cm0(L, B0[:, a, 1] - B0[:, a, 0], "w") for a in (0, 1)] + [cm0(L, U0[:, 1] - U0[:, 0], "w")]
wden = np.bincount(L.widx, L.p, minlength=L.nw)
if os.environ.get("R12_WFEATS") == "static":  # W-only fit on the static per-arm truths, no g weight
    wfeats = [F[:, a] for F in feats for a in (0, 1)]
MODE = os.environ.get("R12_PSEUDO", "oracle")


def cm_oracle(LL, f, key):
    out = cm0(LL, f, key)
    if key == "wa":
        for a in (0, 1):
            X = np.column_stack([np.ones(LL.nw)] + [F[:, a] for F in feats])
            ok = den[:, a] > 0
            beta = pop.wls(X[ok], out[ok, a], den[ok, a])
            out[:, a] = X @ beta
    elif key == "w":
        X = np.column_stack([np.ones(LL.nw)] + wfeats)
        out = X @ pop.wls(X, out, wden)
    return out


if MODE == "oracle":
    pop.cm = cm_oracle
blocks, deltas = f3.blocks, f3.deltas
th0 = pop.static_fit(L, nu0, blocks); eff0 = f3.static_eff(th0)
pop.cm = cm0
sd = f3.static_sd(L, nu0, th0)
if MODE == "oracle":
    pop.cm = cm_oracle
print(f"law {law_name} pseudo {MODE}: truth blocks " + " ".join(f"{x:.6f}" for x in th0))
for c in ([] if cells == "truth" else cells.split(";")):
    nu, pk, us = f3.build(c); f3.set_pseudo(pk or "p2")
    out = f"  {c:10s} |"
    if os.environ.get("F3_MODE", "static") != "ipsi":
        e = f3.static_eff(pop.static_fit(L, nu, blocks, pwrong=pk is not None, ustyle=us))
        out += " ".join(f"{(e[k] - eff0[k]) / sd[k]:+7.3f}" for k in eff0)
    print(out, flush=True)
    f3.set_pseudo("p2")
