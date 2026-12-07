"""T1 exact checks of the design variances.
Case-control design I: SE^2 == n^-2 sum_y n_y/(n_y-1) sum_{Y=y}(IC - mean_y IC)^2.
Two-phase: sum C/pi* == n (no row at the bound); IC nonzero off phase two; SE^2 == Var_n(IC)/n;
the extra record keys; cross-fit folds stratified by C."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import ATE, CausalStudy, PointTreatment, CaseControl
from cleverly.datasets import make_binary_outcome
LR = lambda: LogisticRegression(max_iter=1000)
pop, _ = make_binary_outcome(n=6000, seed=6); prev = float(pop.Y.mean())
cc = pd.concat([pop[pop.Y == 1].sample(frac=0.3, random_state=6), pop[pop.Y == 0].sample(frac=0.3, random_state=6)], ignore_index=True)
for cf in (False, True):
    r = CausalStudy(cc, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), case_control=CaseControl(prevalence=prev))).estimate(
        ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=cf, random_state=0)
    ic = np.asarray(r.influence_curves["ate"], float); y = cc.Y.to_numpy(); n = len(y)
    hand = sum((y == v).sum() / ((y == v).sum() - 1) * ((ic[y == v] - ic[y == v].mean()) ** 2).sum() for v in (0, 1)) / n**2
    print(f"case-control cf={cf}: se^2 {r['ate'].std_error**2:.6e} hand {hand:.6e} rel {r['ate'].std_error**2/hand-1:+.1e}; iid var {ic.var(ddof=1)/n:.6e}; extra {sorted(r.extra['case_control'])[:8]}")
    rp = CausalStudy(cc, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), case_control=CaseControl(prevalence=prev, prevalence_se=0.01))).estimate(
        ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=cf, random_state=0)
    a0 = ic[y == 1].mean() / 1 - ic[y == 0].mean()
    print(f"   prevalence_se=0.01: se^2 {rp['ate'].std_error**2:.6e}; label {rp['ate'].support.label} vs {r['ate'].support.label}")

cohort, _ = make_binary_outcome(n=3000, seed=3); rng = np.random.default_rng(3)
cohort["pi"] = np.where(cohort.Y == 1, 0.8, 0.3); cohort["C"] = (rng.random(len(cohort)) < cohort.pi).astype(float)
cohort.loc[cohort.C == 0, ["A", "W3"]] = np.nan
for cf in (False, True):
    for declared in (True, False):
        kw = dict(sampling_probability="pi") if declared else {}
        r = CausalStudy(cohort, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), phase_two="C", phase_one=("W1", "W2", "Y"), **kw)).estimate(
            ATE(), outcome_learner=LR(), treatment_learner=LR(), sampling_learner=LR(), phase_one_learner=LinearRegression(), cross_fit=cf, random_state=0)
        ic = np.asarray(r.influence_curves["ate"], float); C = cohort.C.to_numpy() == 1; n = len(ic)
        ex = r.extra["two_phase"]
        print(f"two-phase cf={cf} declared={declared}: psi {r['ate'].psi:.4f} se^2 {r['ate'].std_error**2:.4e} var/n {ic.var(ddof=1)/n:.4e}; IC off phase two nonzero share {np.mean(ic[~C]!=0):.2f}; label {r['ate'].support.label}")
        print("    extra keys:", sorted(ex)[:20])
