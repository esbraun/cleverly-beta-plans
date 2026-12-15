"""P01: wall time and dictionary width of one default adaptive TMLE fit on a small trial.

Fuzzer case point-trial-external (harness data "point", p covariates, S drawn at random with
P(S=1)=0.5), L0 learners, default AdaptiveTMLEMethod (form="cv", 5 folds). Prints the wall
time, the phi and psi widths and the hottest functions.

    PYTHONPATH=<audit folder> python p01_atmle_small_time.py N P
"""
import cProfile, pstats, sys, time, warnings
import numpy as np
warnings.simplefilter("ignore")
import cleverly
from cleverly.methods import AdaptiveTMLEMethod, ModelSpec
from harness import data, learners as L

n, p = int(sys.argv[1]), int(sys.argv[2])
frame, truth = data.make("point", n=n, p=p, seed=0, n_truth=5000)
frame["S"] = (np.random.default_rng(13).uniform(size=n) < 0.5).astype(int)
d = truth.design
study = cleverly.CausalStudy(frame, design=cleverly.TrialWithExternalData(
    outcome=d["outcome"], treatment=d["treatment"], adjustment=d["adjustment"], source="S"))
effect = study.identify(cleverly.TrialATE(population="pooled"))
method = AdaptiveTMLEMethod(models=ModelSpec(outcome_learner=L.l0("classification"),
                                             treatment_learner=L.l0("classification")))
print("planned:", effect.planned_fits(method))
prof = cProfile.Profile(); t = time.time(); prof.enable()
res = effect.estimate(method, random_state=0)
prof.disable(); print("wall", round(time.time() - t, 1))
wm = res.working_models[0]
print("estimate", res.estimate.psi, res.estimate.std_error)
print("phi width", len(wm.effect_columns) if hasattr(wm, "effect_columns") else None)
for attr in ("phi_names", "psi_names"):
    pass
pstats.Stats(prof).sort_stats("cumulative").print_stats(18)
