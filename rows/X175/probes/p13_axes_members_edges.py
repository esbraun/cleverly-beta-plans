"""P13: bound, benchmark and simulated surface on regime, MSM and incremental fits;
SimulatedConfoundingResult members; latent cluster/mixed; DRTMLE; separable calibration."""
import numpy as np, pandas as pd, traceback
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import (CausalStudy, PointTreatment, RegimeContrast, MSMProjection, IncrementalEffect,
                      TMLEMethod, CrossFitting, ATE)
from cleverly.interventions import Static, Rule, Incremental
from cleverly.msm import MSM
from cleverly.sensitivity import ConfounderStrengthGrid
from cleverly.datasets import make_linear_ate

def attempt(label, f):
    try:
        r = f(); print(label, "->", r); return r
    except Exception as ex:
        print(label, "->", type(ex).__name__, str(ex)[:300]); return None

frame, _ = make_linear_ate(800, seed=3)
ADJ = ("W1", "W2", "W3", "W4")
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ))
IN = TMLEMethod(cross_fitting=CrossFitting(enabled=False))
kw = dict(method=IN, outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
          random_state=3, simultaneous=False)
GRID = ConfounderStrengthGrid(treatment=(0.0, 0.2), outcome=(0.0, 0.3))

class Design:
    def __call__(self, a, w):
        return np.column_stack([np.ones(len(w)), np.full(len(w), a == 1)])
fits = {}
fits["regime"] = attempt("regime fit", lambda: study.identify(RegimeContrast(
    (Static(0, name="never"), Rule(lambda w: (np.asarray(w["W1"]) > 0).astype(int), name="w1pos", rule_kind="known")), reference="never")).estimate(**kw))
fits["msm"] = attempt("msm fit", lambda: study.identify(MSMProjection(MSM(design=Design(), terms=("intercept", "treatment"), design_kind="known"))).estimate(**kw))
fits["incr"] = attempt("incremental fit", lambda: study.identify(IncrementalEffect(
    (Incremental(0.5), Incremental(1.0, name="natural"), Incremental(2.0)), reference="natural")).estimate(**kw))
for name, r in fits.items():
    if r is None: continue
    print("\n==", name, list(r.estimates)[:6], {a: str(k) for a, k in list(r.parameter_keys.items())[:4]})
    alias = [a for a in r.estimates if r.estimates[a] is not None][-1]
    psi = r.estimates[alias].psi
    print("alias", alias, "psi", psi)
    b = attempt(f"{name} bound", lambda: r.sensitivity.omitted_confounding(estimand=alias))
    if b is not None:
        print("  bound", b.lower, b.upper, b.features, getattr(b, "limit_reading", None))
    bm = attempt(f"{name} benchmark W1", lambda: r.sensitivity.benchmark(estimand=alias, covariates=["W1"]))
    s = attempt(f"{name} simulated", lambda: r.sensitivity.simulated_confounding(estimand=alias, grid=GRID, random_state=3))
    if s is not None:
        f = s.to_frame(); print(f.to_string()[:900])
        zero = [c for c in s.successful_cells if np.all(np.atleast_1d(c.treatment_strength) == 0) and c.outcome_strength == 0]
        print("  complete", s.complete, "failures", len(s.failures), "cells", len(s.successful_cells),
              "zero cell est", [c.estimate for c in zero], "target_measure", s.target_measure,
              "refit_population", s.refit_population)
        print("  population_lines", s.population_lines())
        attempt("  summary", lambda: len(str(s.summary())))
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        attempt("  plot", lambda: (s.plot(), len(plt.get_fignums()))[1])
        plt.close("all")

print("\n== latent levels on ATE")
frame["cl"] = np.arange(len(frame)) % 40
cstudy = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ, cluster="cl"))
r = attempt("cluster fit", lambda: cstudy.estimate(ATE(), **kw))
for lvl, rho in (("cluster", None), ("mixed", 0.5), ("row", None), ("mixed", None), ("cluster", 0.5)):
    s = attempt(f"latent {lvl} rho={rho}", lambda: r.sensitivity.simulated_confounding(grid=GRID, random_state=3, latent_level=lvl, latent_rho=rho))
    if s is not None:
        print("  ", [round(c.estimate, 4) for c in s.successful_cells], s.population_lines()[:2])

print("\n== DRTMLE")
from cleverly import DRTMLEMethod
pass

print("\n== separable calibration")
sep = frame.copy(); sep["Z"] = np.where(sep["A"] == 1, 1.0, -1.0) + 0.01 * np.random.default_rng(0).normal(size=len(sep))
sstudy = CausalStudy(sep, design=PointTreatment(outcome="Y", treatment="A", adjustment=ADJ + ("Z",)))
sr = attempt("sep fit", lambda: sstudy.estimate(ATE(), **kw))
if sr is not None:
    s = attempt("sep simulated w/ Z benchmark", lambda: sr.sensitivity.simulated_confounding(grid=GRID, random_state=3, benchmark_covariates=("Z", "W1")))
    if s is not None:
        print(s.calibration_frame().to_string())

print("\n== DRTMLE (cross-fitted, q_bounds declared)")
dr = attempt("drtmle fit", lambda: study.estimate(ATE(), method=DRTMLEMethod(reduced_crossfit="pooled",
    reduced_outcome_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression(),
    reduced_treatment_learner=LogisticRegression(max_iter=1000)), outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000), n_folds=2, q_bounds=(float(frame.Y.min()) - 5, float(frame.Y.max()) + 5), random_state=3))
if dr is not None:
    attempt("drtmle bound", lambda: dr.sensitivity.omitted_confounding())
    attempt("drtmle bound consistent", lambda: dr.sensitivity.omitted_confounding(assume_consistent_mechanism=True))
    attempt("drtmle benchmark", lambda: dr.sensitivity.benchmark(covariates=["W1"]))
    attempt("drtmle simulated", lambda: dr.sensitivity.simulated_confounding(grid=GRID, random_state=3))
