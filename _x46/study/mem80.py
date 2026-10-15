import os, resource, sys, time, warnings
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies import longitudinal_repeated_crossfit as s
n=int(sys.argv[1])
frame=s.sample("i", n, 777)
t=time.process_time()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r=s.fit_scenario("law_i", frame, simultaneous=True)
print(n, "cpu", round(time.process_time()-t,2), "peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024, flush=True)
