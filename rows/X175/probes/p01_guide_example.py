"""P01: reproduce the user-guide sensitivity examples and their printed numbers."""
import warnings, numpy as np
from _common import guide_fit
from cleverly.sensitivity import ConfounderStrengthGrid

frame, study, fit = guide_fit()
before = frame.copy(deep=True)
e = fit["ate"]
print(f"effect {e.psi:.3f}, 95% CI [{e.ci[0]:.3f}, {e.ci[1]:.3f}]")
gstate = np.random.get_state()[1][:5].copy()
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    quick = fit.sensitivity.run_all()
    print(quick.summary())
    b = fit.sensitivity.omitted_confounding(cf_y=0.05, cf_d=0.05)
    print(b.summary())
    w1 = fit.sensitivity.benchmark(covariates=("W1",), random_state=1)
    print(w1.summary()); print(w1.to_dict())
    bw = fit.sensitivity.omitted_confounding(benchmark=w1)
    print(bw.summary())
    pb = fit.sensitivity.omitted_confounding(cf_y=0.05, cf_d=0.05, nu2_estimator="plugin")
    print(pb.summary()); print("plugin ci_lower", pb.ci_lower, "rva", pb.robustness_value_ci)
    grid = ConfounderStrengthGrid(treatment=(0.0, 0.05, 0.10), outcome=(0.0, 0.25, 0.50))
    s = fit.sensitivity.simulated_confounding(grid=grid, benchmark_covariates=("W1", "W2"), random_state=1)
    print(s.summary())
    print(s.to_frame())
    print(s.calibration_frame())
print("warnings:", [f"{x.category.__name__}: {str(x.message)[:160]}" for x in w])
print("frame unchanged:", frame.equals(before), "global rng untouched:", np.array_equal(gstate, np.random.get_state()[1][:5]))
