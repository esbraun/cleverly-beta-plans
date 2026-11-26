import contextlib, io, json, sys, time, warnings
warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np
from scipy.stats import norm
repo = Path("/home/user/cleverly-tmle")
nb = json.loads((repo / "docs/examples/trial-with-external-data.ipynb").read_text())
cells = {c.get("id"): "".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"}
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(cells["setup"], ns); exec(cells["data"].replace("records_shift = 3 + 2 * prior_utilization", "records_shift = 3"), ns)
g = ns
from cleverly import *
from sklearn.linear_model import LinearRegression, LogisticRegression
simulate = g["simulate"]; large = g["large"]
lp = large[large.in_pilot == 1]
mu0 = 50 + 3*lp.discharge_risk + 2*lp.age; mu1 = mu0 + 5 + 2*lp.discharge_risk
Tb = float((norm.sf((55-mu1)/8) - norm.sf((55-mu0)/8)).mean())
T = float(5 + 2*lp.discharge_risk.mean())
print("truths", T, Tb, flush=True)
cov = ("discharge_risk", "age", "prior_utilization")
fast = ModelSpec(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000))
mb = ModelSpec(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000))
def m(**kw): return AdaptiveTMLEMethod(models=kw.pop("models", fast), runtime=Runtime(random_state=1), **kw)
def d(y="transition_score"): return TrialWithExternalData(outcome=y, treatment="transition_navigation", adjustment=cov, source="in_pilot")
seeds = [int(s) for s in sys.argv[1].split(",")]
t0 = time.time()
for seed in seeds:
    fr = simulate(3000, seed=seed)
    pilot = fr[fr.in_pilot == 1]
    alone = CausalStudy(pilot, design=PointTreatment(outcome="transition_score", treatment="transition_navigation", adjustment=cov)).identify(ATE()).estimate(method=TMLEMethod(models=fast, cross_fitting=CrossFitting(enabled=False)))
    eff = CausalStudy(fr, design=d()).identify(TrialATE(population="trial"))
    de = eff.estimate(method=m()); fa = eff.estimate(method=m(force_arm=True))
    co = fr[(fr.in_pilot == 1) | (fr.transition_navigation == 0)]
    cf = CausalStudy(co, design=d()).identify(TrialATE(population="trial")).estimate(method=m())
    bf = fr.assign(good=(fr.transition_score > 55).astype(int))
    bi = CausalStudy(bf, design=d("good")).identify(TrialATE(population="trial")).estimate(method=m(models=mb))
    row = dict(seed=seed, se_alone=alone.estimate.std_error, se_def=de.estimate.std_error, se_force=fa.estimate.std_error, se_co=cf.estimate.std_error,
               b_psi=bi.estimate.psi, b_se=bi.estimate.std_error, b_lo=bi.estimate.ci[0], b_hi=bi.estimate.ci[1],
               co_cov=cf.estimate.ci[0] <= T <= cf.estimate.ci[1], fa_cov=fa.estimate.ci[0] <= T <= fa.estimate.ci[1])
    print(json.dumps({k: (float(v) if not isinstance(v, (bool, np.bool_)) else bool(v)) for k, v in row.items()}), flush=True)
print("secs", time.time() - t0)
