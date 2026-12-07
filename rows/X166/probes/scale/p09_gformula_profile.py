"""X166 p09: where the parametric g-formula spends its time on the harness longitudinal law
(5 nodes, 10 Gaussian covariates per node). Usage: python p09_gformula_profile.py N P [n_draws]
(run from the audit folder so `harness` imports)."""
import cProfile, pstats, sys, time, warnings
warnings.simplefilter("ignore")
import cleverly
from harness.data import make

n, p = int(sys.argv[1]), int(sys.argv[2])
draws = int(sys.argv[3]) if len(sys.argv) > 3 else 10
frame, truth = make("longitudinal", n=n, p=p, seed=0)
design = dict(truth.design)
study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**design))
est = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
method = cleverly.ParametricGFormulaMethod(covariate_types={c: "normal" for b in design["time_varying"] for c in b}, n_draws=draws)
prof = cProfile.Profile()
t = time.time()
prof.enable()
r = study.estimate(est, method=method, random_state=0)
prof.disable()
print(f"n={n} p={p} n_draws={draws} wall={time.time() - t:.1f}s")
print(r.to_frame()[["estimand", "psi", "std_err"]].to_string())
print("truth", truth.values)
pstats.Stats(prof).sort_stats("cumulative").print_stats(25)
