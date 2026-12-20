"""M3-1 timing probe (review 3): block C per-draw costs and the replay share of a fit.

PYTHONPATH=src:. python timing4.py      (from the F18 worktree; single process, about 6-10 min)

For each fit, cProfile splits the wall time into the whole fit and the targeting step
(``TMLE._targeted_draw``), which is what a variant replay re-runs (``d1_select.py``: a variant
"only re-runs targeting, the calibration and the interval"). So replay ~= targeting + the
post-targeting curve; the nuisance fits are cached.
"""
import cProfile, pstats, time, warnings, io
import numpy as np
warnings.simplefilter("ignore")
from tests.studies import few_cluster_arm_means as am
from tests.studies import few_cluster_point_estimands as pe

def prof(fn):
    pr = cProfile.Profile(); t0 = time.perf_counter(); pr.enable(); fn(); pr.disable()
    wall = time.perf_counter() - t0
    st = pstats.Stats(pr); tgt = 0.0
    for (f, l, name), (cc, nc, tt, ct, callers) in st.stats.items():
        if name == "_targeted_draw" and f.endswith("tmle.py"):
            tgt = max(tgt, ct)
    return wall, tgt

def warm():
    f = am.draw("equal10", 10, 1); am.fit_estimates("tmle_stacked_estimated", f, 10)
warm()
print("fit | law | J | reps | unprofiled s/draw | profiled s/draw | targeting s/draw (profiled) | share")
def plain(fn):
    t0 = time.perf_counter(); fn(); return time.perf_counter() - t0
fams = [k for k in am.FITS if am.FITS[k] != am.LTMLE_FAMILY]
for fit in ("drtmle_known", "tmle_stacked_estimated", "tmle_in_sample_estimated", "tmle_fold_evaluated_estimated", "tmle_stacked_d5_known", "tmle_stacked_d5_estimated"):
    for J in ((6, 10, 20) if fit == "drtmle_known" else (10,)):
        if J not in am.ladder(fit): continue
        reps = 4 if fit == "drtmle_known" else 6
        W = T = P = 0.0
        for r in range(reps):
            f = am.frame_of(fit, am.draw("equal10", J, 100 + r), 100 + r)
            P += plain(lambda: am.fit_estimates(fit, f, J))
            w, t = prof(lambda: am.fit_estimates(fit, f, J)); W += w; T += t
        print(f"{fit} | equal10 | {J} | {reps} | {P/reps:.3f} | {W/reps:.3f} | {T/reps:.3f} | {T/W:.2f}", flush=True)
# point-estimands strata laws, both options, every family that fits them
for name in ("equal10_strata",):
    for option in ("stratum_row", "stratum_cluster"):
        for fit in pe.CONFIGURATIONS:
            if option not in pe.options_of(fit, name): continue
            J = 10
            W = T = P = 0.0; reps = 2
            for r in range(reps):
                f = pe.draw(name, J, option, 500 + r)
                P += plain(lambda: pe.fit_result(fit, option, name, f, J))
                w, t = prof(lambda: pe.fit_result(fit, option, name, f, J)); W += w; T += t
            print(f"{fit} | {name}:{option} | {J} | {reps} | {P/reps:.3f} | {W/reps:.3f} | {T/reps:.3f} | {T/max(W,1e-9):.2f}", flush=True)
