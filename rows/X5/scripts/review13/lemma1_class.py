"""Review 13: the q3 Lemma-1 arm (M19) under rev 8.6's Lemma-1 class.

Rev 8.6 (5.3 Learners) fits the Lemma-1 u, per (a', z), by least squares on 1 and "the true
E[b(a', z, M, W) c(z) | A = a', Z = z, W]". The pseudo-outcome b c uses the cell's own g, q, h, r,
so in the q3 cell its conditional mean is (q3 / q)(z | a', W) times the true-nuisance one. This
script fits the class two ways on the grid, with cell masses as weights:
  truec: the feature is E[b c | a', z, W] with c at the TRUE nuisances (a fixed, cell-free class);
  cellc: the feature is E[b c | a', z, W] with c at the cell's nuisances (the target itself).
and prints the q3+L1u static limit (efficient SD) next to the exact conditional mean.
Usage, from rows/X5/scripts/plan:
  POP_STATIC_TILT=weighted F3_MODE=static python ../review13/lemma1_class.py <law>
"""
import os
import sys

sys.path.insert(0, os.getcwd())
law = sys.argv[1]
sys.argv = ["final3.py", law, "truth"]
import numpy as np  # noqa: E402
import pop  # noqa: E402
import final3 as f3  # noqa: E402

L, nu0 = f3.L, f3.nu0
cm0 = pop.cm
th0 = pop.static_fit(L, nu0, f3.blocks); eff0 = f3.static_eff(th0); sd = f3.static_sd(L, nu0, th0)
w = L.widx
gA, qz, fl = pop.gA, pop.qz, pop.fl


def target(nu, ap, as_):
    G, Q, B, H, R = (nu[k] for k in "GQBHR")
    out = []
    for z in (0, 1):
        c1 = gA(G, ap)[w] * qz(Q, z, ap)[w] * H[:, as_] / (fl(gA(G, as_))[w] * fl(R[:, ap, z]) * fl(H[:, ap]))
        out.append(cm0(L, B[:, ap, z] * c1, "waz"))
    return out  # per z: (nw, 2, 2)


den = np.bincount((L.widx * 2 + L.A) * 2 + L.Z, L.p, minlength=4 * L.nw).reshape(L.nw, 2, 2)
orig_fit = pop.static_fit


def fit_lemma(nu, mode):
    if mode == "exact":
        pop.cm = cm0
        return orig_fit(L, nu, f3.blocks, ustyle="lemma1")
    feat_nu = nu0 if mode == "truec" else nu
    du = []
    for ap, as_ in f3.blocks:
        tz = target(nu, ap, as_)
        fz = target(feat_nu, ap, as_)
        u = []
        for z in (0, 1):
            y, F = tz[z][:, ap, z], fz[z][:, ap, z]
            X = np.column_stack([np.ones(L.nw), F]); ok = den[:, ap, z] > 0
            u.append(X @ pop.wls(X[ok], y[ok], den[ok, ap, z]))
        du.append(u[1] - u[0])
    return pop._static_weighted(L, nu, f3.blocks, du, False, True, False)


for c in ("q3+L1u", "L1u", "q3"):
    nu, pk, us = f3.build(c)
    row = f"law {law} {c:7s}"
    for mode in ("exact", "truec", "cellc"):
        if us != "lemma1" and mode != "exact":
            continue
        if us == "lemma1":
            e = f3.static_eff(fit_lemma(nu, mode))
        else:
            e = f3.static_eff(orig_fit(L, nu, f3.blocks))
        row += f" | {mode}: " + " ".join(f"{(e[k] - eff0[k]) / sd[k]:+7.3f}" for k in eff0)
    print(row, flush=True)
