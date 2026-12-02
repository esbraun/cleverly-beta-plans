import sys, warnings, numpy as np, json
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import _mediation_incremental_law as L, _mediation_static_law as S
from cleverly.estimators import _mediation_targeting as T
lawname, sub = sys.argv[1], "weighted"
cells = sys.argv[3].split(",")
law = L.LAWS[lawname]; grid = S.grid(law)
truth = L.truth(law); full_t = np.concatenate([truth, L.effects(truth)])
def run(cell, **KW):
    est = L.engine(law, cell, seed=0, population=True)
    from cleverly.estimators._mediation_nuisance import draw_folds, fit_nuisances, fit_incremental_pseudo
    from cleverly.utils.bounds import resolve_g_bounds
    data = S.mediation_data(law, grid); y = est._outcome(data)
    folds = draw_folds(data, est.n_folds, est.cross_fit, est.random_state)
    nu = fit_nuisances(data, y, est._learners(data), folds, ())
    ps = fit_incremental_pseudo(data, nu)
    t = T.target_incremental(data, y, nu, ps.oof, est._deltas(data), bound=L.BOUND, alpha=est.submodel_alpha, tol=1e-12, max_passes=5000, submodel=sub, **KW)
    w = np.asarray(data.weights) / np.sum(data.weights)
    psi = t.psi; inf = t.influence
    eff = np.concatenate([psi, L.effects(psi)])
    curves = np.column_stack([inf, *[inf[:, i] - inf[:, k] for i, k in L.contrasts()]])
    sd = np.sqrt(np.sum(w[:, None] * curves**2, axis=0) / L.N)
    return eff, sd, t.passes, max(t.final.values())
e0, sd0, _, _ = run("truth")
names = [*L.block_names(), *L.effect_names()]
out = {}
for label, cell, kw in (("g1+no_g_tilt", "g1", {"mutation": "no_g_tilt"}), ("b3+plug_in", "b3", {"targeted": False})):
    e, sd, p, f = run(cell, **kw)
    lim = (e - full_t) / sd0
    out[label] = {"limits": dict(zip(names, np.round(lim, 3).tolist())), "passes": p}
    print(label, p, " ".join(f"{x:+.3f}" for x in lim[5:]), flush=True)
json.dump(out, open(f"/tmp/claude-0/lim/{lawname}_controls.json", "w"), indent=1)
