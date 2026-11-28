"""Paired IID-to-cluster mean-SE ratio per arm on the declared arm-mean laws (plan rev 2, 5.2)."""
import sys, time, warnings
import numpy as np
from scipy.stats import t as tdist
import tests.studies.clustered_unequal_laws as laws
import tests.studies.few_cluster_floor_tmle as m
from tests.studies.few_cluster_floor import influence_variance
from cleverly.estimators import TMLE
from cleverly.learners import GLM
warnings.simplefilter("ignore")
LAWS = {
    "equal10_arms": dict(delta=0.0, gamma=0.0, effect_modifier=8.0, latent=-4.0, eq=True),
    "equal10": dict(delta=0.0, gamma=0.0, effect_modifier=8.0, latent=0.6, eq=True),
    "unequal_informative": dict(delta=laws.DELTA, gamma=laws.GAMMA, effect_modifier=0.0, latent=0.6, eq=False),
    "unequal_arms": dict(delta=laws.DELTA, gamma=laws.GAMMA, effect_modifier=0.0, latent=3.0, eq=False),
}
law = sys.argv[1]; R = int(sys.argv[2]); Js = [int(j) for j in sys.argv[3].split(",")]
p = dict(LAWS[law]); eq = p.pop("eq")
truth = laws.informative_truth(**p)
print(law, "truth", {k: round(truth[k], 4) for k in ("ey0", "ey1", "ate")}, flush=True)
def fit(f):
    roles = {"outcome": "Y", "treatment": "A", "covariates": ["W1", "W2"], "id": "cluster",
             "treatment_probabilities": {1.0: "g1", 0.0: "g0"}}
    s = dict(outcome_learner=m.outcome_learner(), treatment_learner=GLM(family="binomial"),
             targeting_scheme="pooled", estimands=("ey0", "ey1", "ate"), simultaneous=False,
             g_bounds=m.G_BOUNDS, max_iter=100, tol=1e-10, random_state=0, cross_fit=False)
    return TMLE(**s).fit(f, **roles).single()
for J in Js:
    t0 = time.time(); rows = {k: [] for k in ("ey0", "ey1", "ate")}
    for r in range(R):
        rng = np.random.default_rng([20261128, J, r, 0 if eq else 1])
        f = laws.draw_informative(J, rng, sizes=np.full(J, 10) if eq else None, **p)
        g = laws.informative_propensity(f["W1"].to_numpy(), f["W2"].to_numpy())
        f = f.assign(g1=g, g0=1 - g)
        try:
            res = fit(f)
            n = len(f)
            for k in rows:
                e = res[k]; ic = np.asarray(e.influence_curve, float)
                rows[k].append((float(np.sqrt(influence_variance(e.influence_curve))), float(e.plugin_std_error), e.psi, float(e.reference_df) if e.reference_df is not None else np.inf))
        except Exception as exc:
            print('ERR', repr(exc)[:200]); continue
    out = []
    crit = tdist.ppf(0.975, J - 1)
    for k, v in rows.items():
        a = np.array(v)
        ratio = a[:, 0].mean() / a[:, 1].mean()
        cov = np.mean(np.abs(a[:, 2] - truth[k]) <= tdist.ppf(0.975, a[:, 3]) * a[:, 1]); dfm = np.median(a[:, 3])
        out.append(f"{k} ratio {ratio:.3f} tcov {cov:.3f} SE/SD {a[:,1].mean()/a[:,2].std(ddof=1):.2f} df {dfm:g}")
    print(law, f"J{J}", len(a), " | ".join(out), f"{time.time()-t0:.0f}s", flush=True)
