import sys, time, collections
sys.path.insert(0, "/tmp/claude-0/g4")
import fixtures
import cleverly.learners._fitting as F
from cleverly import sensitivity as sens
n = int(sys.argv[1])
res = fixtures.fit("continuous_marginal", n)
acc = collections.defaultdict(lambda: [0, 0.0])
orig = F.fit_learner
def timed(learner, *a, **k):
    t = time.perf_counter(); out = orig(learner, *a, **k)
    key = type(learner).__name__ + (":" + str(getattr(learner, "loss", "")) if hasattr(learner, "loss") else "")
    acc[key][0] += 1; acc[key][1] += time.perf_counter() - t
    return out
F.fit_learner = timed
t = time.perf_counter(); out = sens.marginal_sensitivity_bounds(res); total = time.perf_counter() - t
print("total", total)
for k, (c, s) in acc.items(): print(k, c, round(s, 2))
