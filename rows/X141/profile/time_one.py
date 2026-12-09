import cProfile, pstats, sys, time, io
from tests.studies import adaptive_tmle_trial as m
scen = sys.argv[1]; reps = [int(x) for x in sys.argv[2].split(",")]; out = sys.argv[3]
prof = len(sys.argv) > 4 and sys.argv[4] == "prof"
hook = len(sys.argv) > 5 and sys.argv[5] == "hook"
if hook:
    from tests.canonical import atmle_equivalence as eq
    import os, tempfile
    os.environ[eq.ENVIRONMENT] = tempfile.mkdtemp()

    eq.install() if hasattr(eq, "install") else None
rec = m.STUDY
n = rec.sizes(m.PRIMARY_N)[scen]
# warm-up imports
pr = cProfile.Profile() if prof else None
for r in reps:
    key = (scen, r, n)
    frame = m._sample(rec, key)
    t = time.perf_counter(); c = time.process_time()
    if pr: pr.enable()
    row = m._primary(rec, key, frame)[0]
    if pr: pr.disable()
    print(f"{scen} rep={r} n={n} wall={time.perf_counter()-t:.2f} cpu={time.process_time()-c:.2f} fit={row['fit_seconds']:.2f} est={row['estimate']:.6f}", flush=True)
if pr:
    pr.dump_stats(out)
    s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(35); print(s.getvalue())
    s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("tottime").print_stats(25); print(s.getvalue())
