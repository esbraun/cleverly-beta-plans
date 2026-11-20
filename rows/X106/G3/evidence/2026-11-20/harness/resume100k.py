"""Descriptive: a 100k dummy_outcome call of 400 draws, stopped by its progress callback after
draw 200 and resumed from the checkpoint, against an uninterrupted call. Prints one JSON line."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import json, sys, tempfile, time, warnings
warnings.simplefilter("ignore")
sys.argv = [sys.argv[0], "plain", "100000", "400"]
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "measure.py")).read().split("def run(arm):")[0]
exec(compile(src, "measure.py", "exec"))
class Stop(Exception):
    pass
def stop(record):
    if record.completed == 200:
        raise Stop
kwargs = dict(tests=("dummy_outcome",), n_replicates=400, random_state=7)
out = {"n": 100_000, "R": 400, "cleverly": cleverly.__file__}
t = time.perf_counter(); full = refute(result, **kwargs); out["t_uninterrupted"] = time.perf_counter() - t
with tempfile.TemporaryDirectory() as d:
    c = RefutationCheckpoint(d)
    t = time.perf_counter()
    try:
        refute(result, **kwargs, checkpoint=c, progress=stop)
    except Stop:
        pass
    out["t_first_200"] = time.perf_counter() - t
    t = time.perf_counter(); resumed = refute(result, **kwargs, checkpoint=c); out["t_resume"] = time.perf_counter() - t
out["bitwise"] = repr(full) == repr(resumed) and full.tests[0].values == resumed.tests[0].values
print(json.dumps(out), flush=True)
