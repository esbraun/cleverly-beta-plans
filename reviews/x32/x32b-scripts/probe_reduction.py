"""Probe: SDR and IPSI on a repeated outcome with the X32a refusal disabled.

Reads whether (a) the fit keys collapse (is_survival keying in _run_sdr/_run_ipsi),
(b) after fixing the key, each horizon equals the end-of-study fit of the truncated panel.
"""
import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly.longitudinal.estimator as est
from cleverly.longitudinal.estimator import SDR, IPSI
from cleverly.interventions import Incremental
from tests.unit.test_repeated_outcome import panel
from tests.unit.test_repeated_outcome_subclasses import ROLES, _truncated_roles

est.refuse_repeated_outcome = lambda *a, **k: None  # disable the X32a refusal

def fit(kind, regimens, roles, n_folds=1, frame=None, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return kind(regimens, reference=kw.pop("reference", None), outcome_learner=LogisticRegression(),
                    pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(),
                    censoring_learner=LogisticRegression(), n_folds=n_folds, simultaneous=False,
                    random_state=1, **kw).fit(frame if frame is not None else panel(), **roles)

def report(kind, regimens, labels, ref, patched, n_folds=1):
    r = fit(kind, regimens, ROLES, n_folds=n_folds, reference=ref)
    names = list(r.estimates) if hasattr(r, "estimates") else None
    print(kind.__name__, "folds", n_folds, "patched" if patched else "unpatched", "names:", [k for k in r.keys()][:12])
    if not patched:
        return
    worst = 0.0
    for h in (1, 2, 3):
        t = fit(kind, regimens, _truncated_roles(h), n_folds=n_folds, reference=ref)
        for lab in labels:
            a = r.psi(f"ey_regimen[{lab} @ t={h}]"); b = t.psi(f"ey_regimen[{lab}]")
            ic = np.max(np.abs(r.influence_curves[f"ey_regimen[{lab} @ t={h}]"] - t.influence_curves[f"ey_regimen[{lab}]"]))
            worst = max(worst, abs(a - b), ic)
            print(f"  h={h} {lab}: repeated {a:.10f} truncated {b:.10f} |dpsi|={abs(a-b):.2e} max|dIC|={ic:.2e}")
    print("  worst", worst)

mode = sys.argv[1]
if mode == "unpatched":
    report(SDR, {"never": 0, "always": 1}, ["never", "always"], "never", False)
    report(IPSI, [Incremental(0.5), Incremental(2.0)], None, None, False)
else:
    orig = est._fit_key
    # fix: key by reports_curve in the SDR and IPSI branches
    import inspect
    src = inspect.getsource(est._run_sdr).replace("data.is_survival", "data.reports_curve")
    exec(compile(src, "patched_sdr", "exec"), est.__dict__)
    src = inspect.getsource(est._run_ipsi).replace("data.is_survival", "data.reports_curve")
    exec(compile(src, "patched_ipsi", "exec"), est.__dict__)
    for k in (1, 5):
        report(SDR, {"never": 0, "always": 1}, ["never", "always"], "never", True, n_folds=k)
    r = fit(IPSI, [Incremental(0.5), Incremental(2.0)], ROLES)
    print("IPSI names", list(r.keys())[:8])
    labs = [n.split("[")[1].split(" @")[0] for n in r.keys() if n.startswith("ey_regimen") and "t=1]" in n]
    for k in (1, 5):
        report(IPSI, [Incremental(0.5), Incremental(2.0)], labs, None, True, n_folds=k)
