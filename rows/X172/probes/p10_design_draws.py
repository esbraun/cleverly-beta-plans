"""P10: placebo draws and subset draws on design fits (two-phase, case-control, missing treatment):
the permutation stays within its design groups (exact), and each default test runs or refuses by name."""
import warnings, importlib, numpy as np; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome

cohort, _ = make_binary_outcome(n=2000, seed=3)
rng = np.random.default_rng(3)
cohort["pi"] = np.where(cohort["Y"] == 1, 0.8, 0.3)
cohort["C"] = (rng.random(len(cohort)) < cohort["pi"]).astype(float)
cohort.loc[cohort["C"] == 0.0, ["A", "W3"]] = np.nan

two_phase_study = CausalStudy(
    cohort,
    design=PointTreatment(
        outcome="Y",
        treatment="A",
        adjustment=("W1", "W2", "W3"),
        phase_two="C",
        phase_one=("W1", "W2", "Y"),
        sampling_probability="pi",
    ),
)
two_phase_effect = two_phase_study.estimate(
    ATE(),
    outcome_learner=LogisticRegression(max_iter=1000),
    treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,
    random_state=0,
)
import pandas as pd

from cleverly import CaseControl

population, _ = make_binary_outcome(n=2000, seed=6)
prevalence = float(population["Y"].mean())
cases = population[population["Y"] == 1].sample(frac=0.3, random_state=6)
controls = population[population["Y"] == 0].sample(frac=0.6, random_state=6)
case_control_sample = pd.concat([cases, controls], ignore_index=True)

case_control_study = CausalStudy(
    case_control_sample,
    design=PointTreatment(
        outcome="Y",
        treatment="A",
        adjustment=("W1", "W2", "W3"),
        case_control=CaseControl(prevalence=prevalence),
    ),
)
case_control_effect = case_control_study.estimate(
    ATE(),
    outcome_learner=LogisticRegression(max_iter=1000),
    treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,
    random_state=0,
)

from cleverly.validation import refute
rmod = importlib.import_module("cleverly.validation.refute")
captured = []
orig = rmod._permuted_treatment
def spy(data, rng):
    out = orig(data, rng); captured.append((data, out)); return out
rmod._permuted_treatment = spy
for label, fit in (("two-phase", two_phase_effect), ("case-control", case_control_effect)):
    for tests in (("placebo",), ("random_common_cause",), ("subset",), ("subset_ladder",)):
        captured.clear()
        kw = dict(tests=("subset",), subset_fraction=(0.7, 0.4)) if tests == ("subset_ladder",) else dict(tests=tests)
        try:
            r = refute(fit, n_replicates=3, random_state=1, **kw)
            print(label, tests, "OK", [(t.rung, round(t.statistic, 3) if t.statistic is not None else None) for t in r.tests])
        except Exception as e:
            print(label, tests, type(e).__name__, str(e)[:200])
        for data, new in captured[:1]:
            old = np.asarray(data.treatment, dtype=float)
            if getattr(data, "case_control", None) is not None:
                y = np.asarray(data.outcome, dtype=float)
                print("   treated count by outcome stratum, old vs placebo:", [(int(np.nansum(old[y == v])), int(np.nansum(new[y == v]))) for v in (0.0, 1.0)])
            if getattr(data, "two_phase", None) is not None:
                p2 = data.two_phase.phase_two
                print("   phase-one rows unchanged:", np.array_equal(old[~p2], new[~p2], equal_nan=True), "phase-two multiset kept:", sorted(old[p2]) == sorted(new[p2]))

# Default 20 draws, and the crude association the within-outcome permutation preserves.
rmod._permuted_treatment = orig
for label, fit in (("two-phase", two_phase_effect), ("case-control", case_control_effect)):
    r = refute(fit, tests=("placebo",), random_state=1)
    pl = r["placebo"]
    print(f"{label} default placebo: mean {np.mean(pl.values):+.4f} t {pl.statistic:+.2f} p {pl.statistic_pvalue:.3g} rung {pl.rung}; fit ate {fit['ate'].psi:+.4f} se {fit['ate'].std_error:.4f}")
d = case_control_sample
print("case-control sample: P(A=1|Y=1) =", round(d.A[d.Y == 1].mean(), 3), " P(A=1|Y=0) =", round(d.A[d.Y == 0].mean(), 3))
# Mutation-free comparison: an unrestricted permutation of A on the same fit design.
rng = np.random.default_rng(0)
perm = case_control_sample.assign(A=rng.permutation(case_control_sample.A.to_numpy()))
pf = CausalStudy(perm, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), case_control=CaseControl(prevalence=prevalence))).estimate(
    ATE(), outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
print(f"one full permutation of A on the case-control sample: ate {pf['ate'].psi:+.4f} se {pf['ate'].std_error:.4f}")
