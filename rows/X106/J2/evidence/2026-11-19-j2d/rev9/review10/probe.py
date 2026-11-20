"""Off-grid probes on the rev 10 constants: MARGIN*draw/peak and predicted/peak at one worker."""
import dataclasses, gc, json, sys, time, tracemalloc, warnings
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9")
from cases import DEFAULTS, build
from cleverly.longitudinal import _memory_guard as G
E = "/home/user/cleverly-beta-plans/rows/X106/J2/evidence/2026-11-19-j2d/rev9/"
G.CONSTANTS.update(json.load(open(E + "constants.json"))); G.MARGIN = 1.35
rec = []
real = G.fit_counts
def spy(*a, **k):
    c = real(*a, **k); rec.append(c); return c
G.fit_counts = spy
G.check_fit.__globals__["fit_counts"] = spy
def run(case, n, warm=True):
    case = {**DEFAULTS, **case}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if warm:
            build(dict(case, T=2, H=min(case["H"], 2), R=min(case["R"], 2)), 1000)[1]()
        e, call = build(case, n)
        rec.clear(); gc.collect()
        tracemalloc.start(); t = time.perf_counter()
        try:
            call(); status = "ok"
        except Exception as exc:
            status = f"{type(exc).__name__}: {str(exc)[:150]}"
        s = time.perf_counter() - t
        peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    if not rec:
        print(case, status); return
    c = dataclasses.replace(rec[0], jobs=1)
    d = G.draw_bytes(c)
    print(f"{json.dumps({k: case[k] for k in ('est','T','R','folds','H','J','P','levels') })} n={n} fam={c.family} width={c.width} "
          f"peak={peak/2**20:.1f}MiB margined/peak={G.MARGIN*d/peak:.3f} pred/peak={G.predicted_bytes(c)/peak:.3f} {status} {s:.0f}s", flush=True)
for spec in sys.argv[2:]:
    run(json.loads(spec), int(sys.argv[1]))
