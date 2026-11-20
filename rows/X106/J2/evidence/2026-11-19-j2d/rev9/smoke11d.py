import sys, tracemalloc, warnings, json
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9")
from cases import build, DEFAULTS
from cleverly.longitudinal import _memory_guard as G
for dens in ("binned", "index", "classifier"):
    for est in ("mtp", "sdr_mtp"):
        for B in (20, 320):
            case = {**DEFAULTS, **dict(est=est, T=2, R=4, folds=1, H=1, B=B, density=dens)}
            eng, call = build(case, 2000)
            tracemalloc.start()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try: call(); st = "ok"
                except Exception as e: st = f"{type(e).__name__}: {str(e)[:120]}"
            peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
            print(dens, est, B, st, round(peak / 2**20, 1), "MiB", flush=True)
