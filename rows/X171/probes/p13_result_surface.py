"""X171 p13: the result surface of the symbol map (curve, initial_estimates, n_folds,
replayability, contrast, ratio, summary) on a small in-sample Cox fit.

Run from a cleverly-tmle clone: python <plans>/rows/X171/probes/p13_result_surface.py
"""
import sys, os, warnings
sys.path.insert(0, os.getcwd())
from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
from tests.studies import continuous_time_longitudinal_law as laws

warnings.simplefilter("ignore")
cox = [CoxHazard("main")]
r = ContinuousLongitudinalTMLE([10.0, 20.0], regimes={"always": 1, "never": 0}, reference="never",
                               causes=laws.CAUSES, cross_fit=False, random_state=0,
                               hazard_library=cox, visit_library=cox, censoring_library=cox
                               ).fit(laws.sample_ct(600, 7), **laws.COLUMNS)

def show(label, f):
    try:
        out = f()
        print(f"[OK ] {label}: {str(out)[:400]}")
        return out
    except Exception as e:
        print(f"[ERR] {label}: {type(e).__module__}.{type(e).__name__}: {str(e)[:300]}")

ie = show("initial_estimates keys == difference/level keys", lambda: sorted(r.initial_estimates) == sorted(k for k in r if not k.startswith("rr_")))
show("initial_estimates finite in [-1,1]", lambda: all(-1 <= v <= 1 for v in r.initial_estimates.values()))
show("n_folds (in-sample)", lambda: r.n_folds)
c = show("curve()", lambda: r.curve())
show("curve() psi matches mapping", lambda: all(abs(row.psi - r[row.parameter].psi) < 1e-15 for row in c.itertuples()) if hasattr(c, "itertuples") and "parameter" in getattr(c, "columns", []) else list(getattr(c, "columns", [])))
show("curve(times=[20])", lambda: r.curve(times=[20.0]).shape)
show("curve(times=[15]) not a target", lambda: r.curve(times=[15.0]))
show("curve('survival') with two causes", lambda: r.curve("survival"))
show("replayability", lambda: r.replayability)
K1, K2 = "cif_regimen[always, cause1 @ t=20]", "cif_regimen[always, cause2 @ t=20]"
show("contrast sum of causes", lambda: (r.contrast(lambda x: x[0] + x[1], [K1, K2]), r[K1].psi + r[K2].psi))
show("contrast unknown name", lambda: r.contrast(lambda x: x[0], ["nope"]))
show("contrast names as one string", lambda: r.contrast(lambda x: x[0], K1))
show("ratio valid pair", lambda: r.ratio("cif_regimen[always, cause1 @ t=10]", "cif_regimen[never, cause1 @ t=10]"))
show("summary() first lines", lambda: str(r.summary()).splitlines()[:6])
show("validate", lambda: r.validate())
