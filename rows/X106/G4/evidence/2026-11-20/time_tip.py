import sys, time
sys.path.insert(0, "/tmp/claude-0/g4")
import fixtures, cleverly
from cleverly import sensitivity as sens
n=int(sys.argv[1]); res = fixtures.fit("missingness", n)
t=time.perf_counter(); out=sens.tipping_gamma(res); print(cleverly.__file__, n, "tipping", time.perf_counter()-t, out, flush=True)
