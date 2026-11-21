import cProfile, pstats, sys, time, io
sys.path.insert(0, "/tmp/claude-0/g4")
import fixtures
from cleverly import sensitivity as sens
case, n = sys.argv[1], int(sys.argv[2])
t=time.perf_counter(); res = fixtures.fit("missingness" if case=="tipping" else ("continuous_marginal" if case=="marginal" else "drtmle"), n); print("fit", time.perf_counter()-t, flush=True)
op = {"tipping": lambda: sens.tipping_gamma(res),
      "marginal": lambda: sens.marginal_sensitivity_bounds(res),
      "trunc": lambda: sens.truncation_curve(res)}[case]
pr = cProfile.Profile(); t=time.perf_counter(); pr.enable(); out = op(); pr.disable()
print("op", time.perf_counter()-t, flush=True)
print(out if not hasattr(out, "shape") else out)
s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(45); print(s.getvalue())
s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("tottime").print_stats(25); print(s.getvalue())
