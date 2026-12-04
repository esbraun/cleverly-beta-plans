import sys, warnings, numpy as np, json
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import _mediation_incremental_law as L, _mediation_static_law as S
from cleverly.estimators import _mediation_targeting as T
lawname, sub = sys.argv[1], sys.argv[2]
cells = sys.argv[3].split(",")
law = L.LAWS[lawname]; grid = S.grid(law)
truth = L.truth(law); full_t = np.concatenate([truth, L.effects(truth)])
def run(cell):
    est = L.engine(law, cell, seed=0, population=True)
    from cleverly.estimators._mediation_nuisance import draw_folds, fit_nuisances, fit_incremental_pseudo
    from cleverly.utils.bounds import resolve_g_bounds
    data = S.mediation_data(law, grid); y = est._outcome(data)
    folds = draw_folds(data, est.n_folds, est.cross_fit, est.random_state)
    nu = fit_nuisances(data, y, est._learners(data), folds, ())
    ps = fit_incremental_pseudo(data, nu)
    t = T.target_incremental(data, y, nu, ps.oof, est._deltas(data), bound=L.BOUND, alpha=est.submodel_alpha, tol=1e-12, max_passes=5000, submodel=sub)
    w = np.asarray(data.weights) / np.sum(data.weights)
    psi = t.psi; inf = t.influence
    eff = np.concatenate([psi, L.effects(psi)])
    curves = np.column_stack([inf, *[inf[:, i] - inf[:, k] for i, k in L.contrasts()]])
    sd = np.sqrt(np.sum(w[:, None] * curves**2, axis=0) / L.N)
    return eff, sd, t.passes, max(t.final.values())
e0, sd0, _, _ = run("truth")
names = [*L.block_names(), *L.effect_names()]
out = {}
for cell in cells:
    try:
        e, sd, p, f = run(cell)
        lim = (e - full_t) / sd0
        out[cell] = {"limits": dict(zip(names, np.round(lim, 3).tolist())), "own_over_eff": dict(zip(names, np.round(sd / sd0, 3).tolist())), "passes": p, "final": f}
        print(cell, p, f"{f:.1e}", " ".join(f"{x:+.2f}" for x in lim[5:]), flush=True)
    except Exception as ex:
        print(cell, "ERROR", ex, flush=True); out[cell] = {"error": str(ex)}
json.dump({"truth_check": float(np.max(np.abs(e0 - full_t))), "cells": out}, open(f"/tmp/claude-0/lim/{lawname}_{sub}.json", "w"), indent=1)
print("truth max err", np.max(np.abs(e0 - full_t)))
