"""Fix-4 part (g) diagnostic: where does the cross-fitted DRTMLE cluster SE inflation come from?

Per draw (fresh seeds, not the study's streams) at the study's settings: the DRTMLE point and
reported cluster SE; the cluster SE of D* alone (reported curve plus the subtracted
corrections); the cluster SE of the corrections alone; the same DRTMLE with
reduced_crossfit="pooled"; and the stacked TMLE on the same draw.
"""
import os, sys, time, warnings
import numpy as np
from cleverly.estimators import DRTMLE, TMLE
import importlib; tmle_module = importlib.import_module("cleverly.estimators.tmle")
from cleverly.inference import influence_variance
from sklearn.linear_model import LinearRegression
from tests.studies.canonical_drtmle import G_BOUNDS as DRTMLE_G_BOUNDS, ColumnLogistic
from tests.studies.clustered_few_cluster_properties import draw
from tests.studies.clustered_unequal_cvtmle import tmle_settings

warnings.simplefilter("ignore")
STASH = {}
_orig = tmle_module.TMLE._corrections
def _spy(self, *a, **k):
    out = _orig(self, *a, **k)
    STASH["corr"] = out
    return out
tmle_module.TMLE._corrections = _spy

sizes, J, R, start = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
roles = {"outcome": "Y", "treatment": "A", "covariates": ["W1", "W2"], "id": "cluster"}
def dr(frame, crossfit):
    s = tmle_settings(n_folds=5, estimands=("ate",), reduced_outcome_learner=LinearRegression(),
        reduced_mechanism_residual_learner=LinearRegression(), reduced_treatment_learner=ColumnLogistic(),
        g_bounds=DRTMLE_G_BOUNDS, reduced_crossfit=crossfit)
    STASH.clear()
    est = DRTMLE(**s).fit(frame, **roles).single()["ate"]
    corr = STASH["corr"]
    arms = sorted(corr)
    c = corr[arms[1]] - corr[arms[0]]  # ate correction, arm 1 minus arm 0 (unscaled; see below)
    return est, c
rows = []
t0 = time.time()
for r in range(start, start + R):
    frame = draw(sizes, J, 7_700_000 + 1000 * J + r)
    cl = np.asarray(frame["cluster"])
    e, c = dr(frame, "foldwise")
    ic = np.asarray(e.influence_curve)
    # scale of the corrections relative to the curve: fit it by least squares of nothing; use
    # D* = ic + k*c, with k chosen so that var matches the reported convention; check both k=1
    se_rep = e.plugin_std_error
    se_dstar = np.sqrt(influence_variance(ic + c, cl))
    se_corr = np.sqrt(influence_variance(c, cl))
    se_iid = np.sqrt(influence_variance(ic))
    ep = e if J > 10 else dr(frame, "pooled")[0]
    t = TMLE(**tmle_settings(n_folds=5, estimands=("ate",))).fit(frame, **roles).single()["ate"]
    rows.append((e.psi, se_rep, se_dstar, se_corr, se_iid, ep.psi, ep.plugin_std_error, t.psi, t.plugin_std_error,
                 np.sqrt(influence_variance(c)), np.sqrt(influence_variance(ic + c)),
                 np.sqrt(influence_variance(np.asarray(t.influence_curve)))))
    np.save(f"{os.environ.get("OUT", ".")}/g2_{sizes}_{J}_{start}.npy", np.array(rows))
a = np.array(rows)
np.save(f"{os.environ.get("OUT", ".")}/g_{sizes}_{J}_{start}.npy", a)
names = ["dr_psi","dr_se","dstar_se","corr_se","dr_iid_se","pool_psi","pool_se","tmle_psi","tmle_se","corr_iid_se","dstar_iid_se","tmle_iid_se"]
print(f"{sizes} J={J} R={R} time={time.time()-t0:.0f}s")
for i,nm in enumerate(names):
    print(f"  mean {nm:13s} {a[:,i].mean():.5f}  sd {a[:,i].std(ddof=1):.5f}")
sd = {k: a[:,i].std(ddof=1) for i,k in [(0,'dr'),(5,'pool'),(7,'tmle')]}
print(f"  SE ratio dr reported/emp sd(dr)   {a[:,1].mean()/sd['dr']:.3f}")
print(f"  SE ratio D*-only/emp sd(dr)       {a[:,2].mean()/sd['dr']:.3f}")
print(f"  SE ratio pooled/emp sd(pool)      {a[:,6].mean()/sd['pool']:.3f}")
print(f"  SE ratio tmle/emp sd(tmle)        {a[:,8].mean()/sd['tmle']:.3f}")
print(f"  IID/cluster (dr) mean ratio       {np.mean(a[:,4]/a[:,1]):.3f}")
print(f"  corr(dr_psi - tmle_psi) sd        {np.std(a[:,0]-a[:,7],ddof=1):.5f}")
