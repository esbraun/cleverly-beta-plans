"""Run with the library and its tests on the import path."""
from tests.unit.test_drtmle_flexible import Means, estimator
from tests.unit.test_drtmle_flexible import support_data, support_frame
from cleverly.estimators.serialize import dumps, loads
from cleverly.validation.drtmle import correction_check

f = support_frame()
d = support_data(f, False)
s = estimator(estimands=("ey0",), reduced_outcome_learner=Means(3), max_outer=2)
r = loads(dumps(s.fit(d).single()))
print("reported", sorted(r.estimates), "saved reductions", r.nuisance.reduced.arms)
print("diagnostic arms", sorted({row.arm for row in correction_check(r, tolerance=1e-5).rows}))
print("retarget", sorted(s.retarget(d, r.nuisance, estimands=("ey1",))[0]))
