"""cleverly SDR (keying patched, refusal disabled) with in-sample saturated cell means on the X32a
law equals the empirical iterated-regression functional (the g-formula of the sample) at every
horizon, for never, always and the rule; at 5 folds the correction moves the estimate."""
import sys, inspect, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
import numpy as np
import cleverly.longitudinal.estimator as est
est.refuse_repeated_outcome = lambda *a, **k: None
for fn in (est._run_sdr, est._run_ipsi):
    exec(compile(inspect.getsource(fn).replace("data.is_survival", "data.reports_curve"), "p", "exec"), est.__dict__)
from cleverly.longitudinal import SDR, LTMLE, Repeated, DynamicRegimen
from cleverly.datasets import make_longitudinal_repeated, REPEATED_RULE_LABEL
from tests.discrete_law_longitudinal import CellMeans
from tests.studies import ltmle_repeated_law as L
from tests.studies.canonical_ltmle_repeated import fit_cleverly  # noqa: F401 (import check)
import tests.studies.canonical_ltmle_repeated as C
n = 40000
frame, truth = make_longitudinal_repeated(n=n, seed=5, backend="pandas")
print([k for k in dir(C) if "regimen" in k.lower() or "RULE" in k][:20])

from tests.studies.canonical_ltmle_repeated import KnownRepeatedMechanism
from tests.studies.fractional_glm import QuasiBinomialGLM
filled = L.with_latent(frame.fillna(0.0).reset_index(drop=True))
wts = np.full(n, 1.0 / n)
plan_of = {"never": "never", "always": "always", C.RULE_LABEL: L.RULE}

def empirical_gformula(plan, h):
    y = filled[f"Y{h}"].to_numpy().astype(float); carried = y
    for t in range(h, 0, -1):
        mask = L.followed_mask(filled, plan, t)
        out = L.conditional_mean(filled, wts, np.nan_to_num(carried), mask, L.history_columns(t))
        carried = np.where(np.isnan(out), np.sum(mask * np.nan_to_num(carried)) / mask.sum(), out)
    return float(np.sum(wts * carried))

def run(kind, n_folds, q, g):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        kw = dict(reference="never", outcome_learner=q, pseudo_learner=q, treatment_learner=g("treatment"),
                  censoring_learner=g("censoring"), n_folds=n_folds, g_bounds=C.G_BOUNDS, simultaneous=True, random_state=0)
        return kind(C.REGIMENS, **kw).fit(frame, **C.COLUMNS)

res = run(SDR, 1, CellMeans(), lambda k: CellMeans())
worst = 0
for lab, plan in plan_of.items():
    for h in (1, 2, 3):
        name = f"ey_regimen[{lab} @ t={h}]"
        if name not in res.keys():
            continue
        e = empirical_gformula(plan, h)
        worst = max(worst, abs(res.psi(name) - e))
print("SDR in-sample saturated vs empirical g-formula, worst |diff|:", worst)
print("band:", type(res.bands).__name__ if hasattr(res, "bands") else None, getattr(getattr(res, "bands", None), "critical_value", None))
# known mechanisms, W-only Q (misspecified), in sample and 5 folds: correction vs plug-in vs truth
from tests.studies.ltmle_repeated_properties import CellMeansOn
for k in (1, 5):
    r = run(SDR, k, CellMeansOn("baseline", CellMeans()), lambda kind: KnownRepeatedMechanism(kind))
    t = run(LTMLE, k, CellMeansOn("baseline", CellMeans()), lambda kind: KnownRepeatedMechanism(kind)) if False else None
    for name in ("ey_regimen[never @ t=3]", "ey_regimen[always @ t=3]", f"ey_regimen[{C.RULE_LABEL} @ t=3]", f"ate_regimen[always vs never @ t=3]"):
        print(k, name, "SDR", round(r.psi(name), 5), "se", round(r[name].std_error, 5), "truth", round(truth[name], 5),
              "W-only plug-in", round(L.BINARY.g_formula(plan_of.get(name.split('[')[1].split(' @')[0], 'never'), 3, history='baseline'), 5) if 'ate' not in name else '')
