"""X176 probe p03: where marginal_bounds spends its time (cProfile), n=2000, p=20, continuous, L0."""
import cProfile, os, pstats, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../external-review/library-audit-2026-12-06"))
from harness import data as hdata, learners as hl
import cleverly
from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod, Targeting

n, p = int(sys.argv[1]), int(sys.argv[2])
frame, truth = hdata.make("point", n=n, p=p, outcome="continuous", n_truth=20_000)
y = frame["Y"]
method = TMLEMethod(models=ModelSpec(outcome_learner=hl.l0("regression"), treatment_learner=hl.l0("classification")),
                    cross_fitting=CrossFitting(), targeting=Targeting(q_bounds=(float(y.min()), float(y.max()))))
result = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design)).identify(cleverly.ATE()).estimate(method)
print("design width", result.data.covariates.shape)
pr = cProfile.Profile(); pr.enable()
result.sensitivity.marginal_bounds(gamma=2.0)
pr.disable()
pstats.Stats(pr).sort_stats("cumulative").print_stats(18)
