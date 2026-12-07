"""C2 for admitted ATT and ATC under the sampling designs. Population from make_binary_outcome
(truth returned). Case-control design I: all cases and an equal count of controls from a cohort,
prevalence declared exactly. Two-phase: W3 measured with pi = 0.8 for cases, 0.3 for controls,
pi declared. Fits with correct-family logistic learners at large n; the estimate should sit within
about 3 SE of the population truth. 10 seeds of 20,000, mean z reported."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import CausalStudy, PointTreatment, CaseControl
from cleverly.datasets import make_binary_outcome
LR = lambda: LogisticRegression(max_iter=2000, C=1e6)
ADJ = ("W1", "W2", "W3")
zs = {}
for seed in range(10):
    pop, truth = make_binary_outcome(n=20000, seed=100 + seed)
    rng = np.random.default_rng(seed)
    prev = truth["ey1"] * 0 + pop.Y.mean()  # cohort prevalence, used as the declared value
    cases = pop[pop.Y == 1]; controls = pop[pop.Y == 0].sample(len(cases), random_state=seed)
    cc = __import__("pandas").concat([cases, controls]).reset_index(drop=True)
    for est_name in ("ate", "att", "atc"):
        est = {"ate": cleverly.ATE(), "att": cleverly.ATT(), "atc": cleverly.ATC()}[est_name]
        st = CausalStudy(cc, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, case_control=CaseControl(prevalence=float(prev))))
        e = st.estimate(est, outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0)[est_name]
        zs.setdefault(("case-control", est_name), []).append((e.psi - truth[est_name]) / e.std_error)
        g = pop.copy(); g["pi"] = np.where(g.Y == 1, 0.8, 0.3); g["C"] = (rng.random(len(g)) < g.pi).astype(float)
        g.loc[g.C == 0, "W3"] = np.nan
        st = CausalStudy(g, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, phase_two="C", phase_one=("W1", "W2", "Y", "A"), sampling_probability="pi"))
        e = st.estimate(est, outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0)[est_name]
        zs.setdefault(("two-phase", est_name), []).append((e.psi - truth[est_name]) / e.std_error)
    print("seed", seed, {f"{k[0]}/{k[1]}": round(v[-1], 2) for k, v in zs.items()}, flush=True)
for k, v in zs.items():
    v = np.array(v)
    print(f"{k[0]:13s} {k[1]:4s} mean z {v.mean():+.2f}  sd z {v.std(ddof=1):.2f}  |z|>1.96 {np.mean(np.abs(v) > 1.96):.2f}  n={len(v)}")
