"""T13 for zipper: state, many replications, failures, and time. Uses the zipper test's stub
estimator (tests.unit.test_plotting_zipper._study). Run from the cleverly-tmle clone."""
import sys, time, warnings, io, traceback, resource
sys.path.insert(0, ".")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cleverly.plotting as P
from tests.unit.test_plotting_zipper import _study
warnings.simplefilter("ignore")
for reps in (12, 1000, 10000):
    t = time.perf_counter(); s = _study(n_replicates=reps); tf = time.perf_counter() - t
    for kw in ({}, {"max_intervals": 200}):
        before = set(plt.get_fignums()); rc0 = {k: str(v) for k, v in plt.rcParams.items()}
        t = time.perf_counter()
        try:
            fig = P.zipper(s, **kw); td = time.perf_counter() - t
            buf = io.BytesIO(); t = time.perf_counter(); fig.savefig(buf, format="svg"); ts = time.perf_counter() - t
            extra = len(set(plt.get_fignums()) - before) - 1
            rc = [k for k, v in plt.rcParams.items() if rc0.get(k) != str(v) and k != "backend"]
            print(f"reps={reps:6d} {str(kw):22s} draw {td:.2f}s svg {ts:.2f}s {len(buf.getvalue())/1e6:.1f} MB extra_figs={extra} rc={rc[:3]} notes={[n[:60] for n in P.notes(fig)][:3]}")
        except Exception as ex:
            fr = traceback.extract_tb(ex.__traceback__)[-1]
            print(f"reps={reps} {kw} {type(ex).__name__}: {str(ex)[:150]} @{fr.filename.split('src/')[-1]}:{fr.lineno}")
        plt.close("all")
    t = time.perf_counter(); fig = s.plot(); print(f"reps={reps:6d} study.plot() {time.perf_counter()-t:.2f}s (study fit {tf:.1f}s)"); plt.close("all")
print("max RSS MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
