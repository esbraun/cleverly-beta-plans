"""cleverly IPSI (keying patched, refusal disabled) with saturated cell means on a sample of the
X32a law equals the observed-data functional of Kim Theorem 3.1 evaluated on the sample's
empirical measure, and its influence curve equals the telescoped Theorem 4.1 EIF there."""
import sys, inspect, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b")
import numpy as np
import cleverly.longitudinal.estimator as est
est.refuse_repeated_outcome = lambda *a, **k: None
for fn in (est._run_sdr, est._run_ipsi):
    exec(compile(inspect.getsource(fn).replace("data.is_survival", "data.reports_curve"), "p", "exec"), est.__dict__)
from cleverly.longitudinal import IPSI, Repeated
from cleverly.interventions import Incremental
from cleverly.datasets import make_longitudinal_repeated
from tests.discrete_law_longitudinal import CellMeans
from tests.studies import ltmle_repeated_law as L
import ipsi_law_check as K

n = int(sys.argv[1]) if len(sys.argv) > 1 else 40000
frame, _ = make_longitudinal_repeated(n=n, seed=11, backend="pandas")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = IPSI([Incremental(0.5), Incremental(2.0)], outcome_learner=CellMeans(), pseudo_learner=CellMeans(),
               treatment_learner=CellMeans(), censoring_learner=CellMeans(), n_folds=1,
               g_bounds=(1e-9, 1.0), simultaneous=True).fit(
        frame, outcome=Repeated(["Y1", "Y2", "Y3"]), treatment=["A1", "A2", "A3"], baseline=["W"],
        time_varying=[[], ["L2"], ["L3"]], censoring=["C1", "C2", "C3"])
print(list(res.keys()))
filled = L.with_latent(frame.fillna(0.0).reset_index(drop=True))
w = np.full(n, 1.0 / n)
worst_psi = worst_ic = 0.0
for d, lab in ((0.5, "odds x0.5"), (2.0, "odds x2")):
    for h in (1, 2, 3):
        psi, phi, _ = K.eif(filled, w, d, h)
        name = f"ey_regimen[{lab} @ t={h}]"
        a = res.psi(name)
        ic = res.influence_curves[name]
        assert np.isfinite(phi).all(); worst_psi = max(worst_psi, abs(a - psi)); worst_ic = max(worst_ic, float(np.max(np.abs(ic - (phi - psi)))))
        print(f"{name}: cleverly {a:.12f} functional {psi:.12f} truth {K.forward(d, h):.6f} se {res[name].std_error:.5f}")
print("worst |psi diff|", worst_psi, "worst |IC diff|", worst_ic)
print("band critical value", getattr(res, "bands", None) and res.bands.critical_value)
