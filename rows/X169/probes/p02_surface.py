"""X169 p02: SurvivalCTMLE surface checks at small n (determinism, n_jobs, keep_learners,
save/load, curve range, rmst, plots, summary) and the SurvivalDRTMLE band claim.

Run from external-review/library-audit-2026-12-06 with PYTHONPATH=. :  $PY ../../rows/X169/probes/p02_surface.py
"""
import io, os, tempfile, traceback, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.methods import CollaborativeTMLEMethod, DRTMLEMethod
from harness.data import make

warnings.simplefilter("ignore")
frame, truth = make("discrete_survival", n=800, p=4, intervals=6, categorical="codes", n_truth=50_000)
grid = tuple(range(1, int(frame["T"].max()) + 1))
design = cleverly.TimeToEvent(time="T", event="E", treatment="A",
                              baseline=tuple(truth.design["baseline"]), grid=grid)
study = cleverly.CausalStudy(frame, design=design)
est = cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(3, 6))
lr = LogisticRegression(max_iter=1000)


def fit(**extra):
    kw = dict(outcome_learner=lr, method=CollaborativeTMLEMethod(), random_state=3,
              hazard_pooling="pooled")
    kw.update(extra)
    return study.estimate(est, **kw)


def line(name, f):
    try:
        print(f"{name}: {f()}")
    except Exception as e:  # noqa: BLE001
        print(f"{name}: RAISED {type(e).__name__}: {str(e)[:300]}")


base = fit()
psi = base.to_frame()["psi"].to_numpy()
print("psi", psi)
line("determinism", lambda: np.array_equal(psi, fit().to_frame()["psi"].to_numpy()))
line("other seed differs", lambda: not np.array_equal(psi, fit(random_state=4).to_frame()["psi"].to_numpy()))
line("n_jobs=2 equal", lambda: np.array_equal(psi, fit(n_jobs=2).to_frame()["psi"].to_numpy()))
line("keep_learners equal", lambda: np.array_equal(psi, fit(keep_learners=True).to_frame()["psi"].to_numpy()))
line("cross_fit=False", lambda: fit(cross_fit=False).to_frame()["psi"].to_numpy())


def saveload():
    d = tempfile.mkdtemp()
    path = os.path.join(d, "r.cleverly")
    base.save(path)
    back = cleverly.load(path)
    return np.array_equal(psi, back.to_frame()["psi"].to_numpy())


line("save/load equal", saveload)
line("curve", lambda: base.curve().to_string()[:600])
line("std_error raises", lambda: base.std_error)
line("summary", lambda: str(base.summary())[:400])
line("selection keys", lambda: list(base.selection)[:4])
line("selection record", lambda: repr(next(iter(base.selection.values())))[:600])
line("rmst", lambda: base.rmst("arm1", 6, versus="arm0"))
line("ratio survival", lambda: base.ratio("arm1", "arm0", view="survival") if hasattr(base, "ratio") else "no ratio")


def plots():
    import matplotlib
    matplotlib.use("Agg")
    import cleverly.plotting as cp
    out = []
    for name in ("learners", "overlap"):
        try:
            getattr(cp, name)(base)
            out.append(f"{name} ok")
        except Exception as e:  # noqa: BLE001
            out.append(f"{name} RAISED {type(e).__name__}: {str(e)[:200]}")
    try:
        base.plot()
        out.append("plot ok")
    except Exception as e:  # noqa: BLE001
        out.append(f"plot RAISED {type(e).__name__}: {str(e)[:200]}")
    return out


line("plots", plots)
line("planned_fits", lambda: repr(study.planned_fits(est, outcome_learner=lr, method=CollaborativeTMLEMethod(),
                                                     random_state=3, hazard_pooling="pooled")))
line("max_memory_bytes", lambda: fit(max_memory_bytes=10**10))
# All-horizon default and the planned count
line("planned default horizons", lambda: repr(study.planned_fits(
    cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0"),
    outcome_learner=lr, method=CollaborativeTMLEMethod(), random_state=3)))
# SurvivalDRTMLE band claim (inference.md: "off; pass simultaneous=True")
dkw = dict(outcome_learner=lr, treatment_learner=lr, censoring_learner=lr, method=DRTMLEMethod(),
           random_state=3)
line("drtmle simultaneous=True", lambda: study.estimate(est, simultaneous=True, **dkw).to_frame().columns.tolist())
line("drtmle default", lambda: study.estimate(est, **dkw).to_frame()[["estimand", "psi"]].to_string())
