"""J2d stage 0, wide designs: the covariate-width term. Usage: grid5.py N OUT.jsonl

Every family at T 2 and 4, R 1 and 2, three folds, every horizon, with 2, 12 and 32 baseline
columns (extra noise columns X1..), so the design-width count p separates from T. Builders from
grid2_cases.py (hazard one node gains the noise columns there) and grid4.py (SDR and IPSI survival,
MTP with 10 bins); each family warmed once at 1,000 rows; recording as grid2.py.
"""
import gc, itertools, json, sys, time, tracemalloc, warnings
sys.path.insert(0, ".")
import grid2_cases  # noqa: E402
from tfix import make  # noqa: E402

n, out = int(sys.argv[1]), sys.argv[2]
sys.argv = ["grid4.py", "1000", "/dev/null", "none"]
g4 = {}
exec(open("grid4.py").read().split("cases = []")[0], g4)


def build(c, n):
    if c["est"] in ("sdr_surv", "ipsi_surv", "mtp"):
        P = c["P"]
        call = g4["build"](dict(c, surv=False), n)
        if P == 2:
            return call
        # grid4's builder has no width option: rebuild with the noise columns through its make.
        orig = g4["make"]
        g4["make"] = lambda nn, T, **kw: _wide(orig, nn, T, P, **kw)
        try:
            return g4["build"](dict(c, surv=False), n)
        finally:
            g4["make"] = orig
    return grid2_cases.build_case(c, n)


def _wide(orig, nn, T, P, **kw):
    frame, tv = orig(nn, T, extra=P - 2, **kw)
    tv = [list(v) for v in tv]
    # The noise columns are baseline covariates: declare them through the first node's list,
    # which grid4's builder passes as time_varying[0] (the baseline list is fixed there).
    tv[0] = [f"X{k + 1}" for k in range(P - 2)] + tv[0]
    return frame, tv


cases = []
for est, T, R, P in itertools.product(("ltmle_eos", "ltmle_surv", "sdr", "ipsi", "sdr_surv", "ipsi_surv", "mtp",
                                       "hz_point", "hz_back", "hz_path"), (2, 4), (1, 2), (2, 12, 32)):
    cases.append(dict(est=est, T=T, R=R, folds=3, H=T if est not in ("ltmle_eos", "sdr", "ipsi", "mtp") else 1, P=P,
                      **({"B": 10} if est == "mtp" else {})))


def quiet(call):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return call()


warmed = set()
with open(out, "a") as fh:
    for c in cases:
        if c["est"] not in warmed:
            warmed.add(c["est"])
            try:
                quiet(build(dict(c, T=2, H=min(c["H"], 2), P=2), 1000))
            except Exception:
                pass
        try:
            call = build(c, n)
        except Exception as e:
            print(c, "build failed", e); continue
        gc.collect(); tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
        start = time.perf_counter(); status, err, result = "ok", None, None
        try:
            result = quiet(call)
        except Exception as e:
            status, err = "refused", f"{type(e).__name__}: {str(e)[:300]}"
        seconds = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1] - base
        del call
        gc.collect(); retained = tracemalloc.get_traced_memory()[0] - base
        tracemalloc.stop(); del result
        rec = dict(c, n=n, status=status, error=err, peak=peak, retained=retained, seconds=seconds)
        fh.write(json.dumps(rec) + "\n"); fh.flush()
        print(" ".join(f"{k}={v}" for k, v in c.items()), status, round(peak / 2**20, 1), round(retained / 2**20, 1),
              round(seconds, 1), (err or "")[:100], flush=True)
