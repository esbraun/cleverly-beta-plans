"""Gaps named by the X152 findings review, one section each.

A  one-step targeting (`Targeting(algorithm="one_step")`) never learns a declared mechanism.
B  T1 fluctuation: each route's targeting step solves its own score equations.
C  `planned_fits` refuses what `estimate` refuses, before any learner, with the same class.
D  warnings: every warning a fit emits is recorded once on `fit_warnings`, with its count.
E  `BackdoorMeanContrast` (C1): identify() records target, axis, reference, intermediate code.
F  C7 global state: matplotlib rcParams, thread pools, NumPy RNG and warning filters unchanged.
G  C3 route edges: an arm with no respondent, an intermediate level absent from one arm, a
   known mechanism with missing outcomes.

Run from this folder with the cleverly-tmle environment's Python.
"""
import sys, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import (CausalStudy, PointTreatment, ATE, NaturalCourseMean,
    PopulationAttributableRisk, PopulationAttributableFraction, ControlledDirectEffect)
from cleverly.methods import TMLEMethod, ModelSpec, CrossFitting, Targeting
from _law import *

n = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
LR = LogisticRegression(max_iter=500)
fails = []
def verdict(ok, tag, extra=""):
    print(f"{'PASS' if ok else 'FAIL'} {tag} {extra}".rstrip())
    if not ok: fails.append(tag)

base = draw(n, 51); base["p0"] = 1 - base["p1"]
miss = draw(n, 52, missing=True); miss["p0"] = 1 - miss["p1"]
cde = draw(n, 53, intermediate=True)
KNOWN = dict(treatment_probabilities={0: "p0", 1: "p1"})
def study(df, **kw):
    return CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, **kw))
def method(tl, cf=True, alg="iterative", **ml):
    return TMLEMethod(models=ModelSpec(outcome_learner=LR, treatment_learner=tl, **ml),
                      cross_fitting=CrossFitting(enabled=cf), targeting=Targeting(algorithm=alg))
warnings.simplefilter("ignore")

print("== A one-step, declared mechanism")
for cf in (False, True):
    for tag, df, dkw, est, ml in [
        ("ATE", base, KNOWN, ATE(), {}),
        ("ey_obs missing", miss, dict(missingness="D", **KNOWN), NaturalCourseMean(), dict(missingness_learner=LR)),
        ("PAR missing", miss, dict(missingness="D", **KNOWN), PopulationAttributableRisk(reference=0), dict(missingness_learner=LR)),
    ]:
        out = []
        for tl in (Tripwire(), Constant(0.3)):
            try:
                r = study(df, **dkw).identify(est).estimate(method(tl, cf, "one_step", **ml), random_state=7)
                fl = {k: v.method for k, v in r.fluctuations.items()}
                out.append((r.to_frame()["psi"].to_numpy(), r.to_frame()["std_err"].to_numpy(), fl))
            except Exception as e:
                out.append(f"{type(e).__name__}: {str(e)[:140]}")
        if all(isinstance(o, tuple) for o in out):
            same = np.array_equal(out[0][0], out[1][0]) and np.array_equal(out[0][1], out[1][1])
            verdict(same and set(out[0][2].values()) == {"one_step"}, f"A {tag} cf={cf}", f"methods={out[0][2]}")
        else:
            verdict(False, f"A {tag} cf={cf}", str(out))

print("== B fluctuation solves each route's score equations")
routes = [
    ("ey_obs missing cf", miss, dict(missingness="D"), NaturalCourseMean(), dict(cross_fit=True)),
    ("ey_obs missing in sample", miss, dict(missingness="D"), NaturalCourseMean(), dict(cross_fit=False)),
    ("PAR missing cf", miss, dict(missingness="D"), PopulationAttributableRisk(reference=0), dict(cross_fit=True)),
    ("PAF missing cf", miss, dict(missingness="D"), PopulationAttributableFraction(reference=0), dict(cross_fit=True)),
    ("PAR complete cf", base, {}, PopulationAttributableRisk(reference=0), dict(cross_fit=True)),
    ("CDE z=0 in sample", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=0.0), dict(cross_fit=False)),
    ("CDE z=1 cf", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0), dict(cross_fit=True)),
    ("known ATE in sample", base, KNOWN, ATE(), dict(cross_fit=False)),
]
for tag, df, dkw, est, ekw in routes:
    r = study(df, **dkw).identify(est).estimate(outcome_learner=LR, treatment_learner=LR,
        missingness_learner=LR, intermediate_learner=LR, random_state=3, **ekw)
    fl = r.fluctuations
    ok = bool(fl) and all(v.converged and np.all(np.abs(v.score) <= 1e-10 * np.maximum(1.0, np.abs(v.score_scale))) for v in fl.values())
    moved = any(np.any(np.abs(v.score_initial) > 1e-8) for v in fl.values())
    names = {k: v.names for k, v in fl.items()}
    verdict(ok and moved and r.score_verdict.passed, f"B {tag}",
            f"names={names} max|score|={max(np.max(np.abs(v.score)) for v in fl.values()):.1e} "
            f"max|score_initial|={max(np.max(np.abs(v.score_initial)) for v in fl.values()):.1e}")
r = study(base).identify(NaturalCourseMean()).estimate(outcome_learner=Tripwire("Q"), treatment_learner=Tripwire(), random_state=3)
verdict(r.fluctuations == {} or all(len(v.names) == 0 for v in r.fluctuations.values()),
        "B complete ey_obs has no fluctuation to solve", f"fluctuations={list(r.fluctuations)}")

print("== C planned_fits refusal parity (tripwire learners)")
# n_folds=1 with cross-fitting now refuses when CrossFitting is built, before either call;
# a refusal at construction counts as the same refusal for both calls.
st = study(miss, missingness="D")
def tm(**cf):
    t = Tripwire()
    return TMLEMethod(models=ModelSpec(outcome_learner=t, treatment_learner=t, missingness_learner=t),
                      cross_fitting=CrossFitting(**cf))
T3 = dict(outcome_learner=Tripwire(), treatment_learner=Tripwire(), missingness_learner=Tripwire(), random_state=1)
cases = [
    ("drtmle", NaturalCourseMean(), (lambda: ("drtmle",)), T3),
    ("collaborative_tmle PAR", PopulationAttributableRisk(reference=0), (lambda: ("collaborative_tmle",)), T3),
    ("fold targeting", NaturalCourseMean(), (lambda: (tm(targeting_scheme="fold"),)), {}),
    ("fold evaluation", NaturalCourseMean(), (lambda: (tm(fold_evaluation=True),)), {}),
    ("stratify_by", NaturalCourseMean(), (lambda: (tm(stratify_by="treatment"),)), {}),
    ("in-sample repeats=2", NaturalCourseMean(), (lambda: (tm(enabled=False, repeats=2),)), {}),
]
for tag, est, args, kw in cases:
    got = []
    for call in ("planned_fits", "estimate"):
        try:
            getattr(st.identify(est), call)(*args(), **kw); got.append("no refusal")
        except Exception as e:
            got.append(type(e).__name__ + ("(TRIPWIRE)" if "TRIPWIRE" in str(e) else ""))
    verdict(got[0] == got[1] and "TRIPWIRE" not in "".join(got) and got[0] != "no refusal",
            f"C {tag}", f"planned_fits={got[0]} estimate={got[1]}")
p = study(base).identify(NaturalCourseMean()).planned_fits(outcome_learner=LR, treatment_learner=LR)
verdict(sum(row.fits for row in p.rows) == 0, "C complete ey_obs plans 0 fits", str([(r.role, r.fits) for r in p.rows]))

print("== D package warnings recorded once with counts")
# The recorder covers warnings the package raises (cleverly/_warnings.py); a learner's own
# warnings, such as scikit-learn's ConvergenceWarning, are outside it by design.
m0w = miss.copy(); m0w.loc[(m0w.A == 0) & (m0w.w1 > -0.5), "D"] = 0; m0w.loc[m0w.D == 0, "Y"] = np.nan
for tag, df, dkw, est, ekw in [
    ("PAR missing cf, treatment learner 0.01", miss, dict(missingness="D"), PopulationAttributableRisk(reference=0), dict(cross_fit=True, treatment_learner=Constant(0.01))),
    ("ey_obs missing in sample, sparse arm-0 response", m0w, dict(missingness="D"), NaturalCourseMean(), dict(cross_fit=False)),
    ("CDE z=1 in sample, treatment learner 0.01", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0), dict(cross_fit=False, treatment_learner=Constant(0.01))),
    ("known ATE, declared p1 clipped", base.assign(p1=np.clip(base.p1, 0.001, 0.999) ** 3).assign(p0=lambda d: 1 - d.p1), KNOWN, ATE(), dict(cross_fit=False)),
]:
    kw = dict(outcome_learner=LR, treatment_learner=LR, missingness_learner=LR, intermediate_learner=LR, random_state=3)
    kw.update(ekw)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            r = study(df, **dkw).identify(est).estimate(**kw)
        except Exception as e:
            print(f"   RAISE {tag}: {type(e).__name__}: {str(e)[:140]}"); continue
    emitted = {}
    for w in caught:
        if not w.category.__module__.startswith("cleverly"): continue
        key = w.category.__name__
        emitted[key] = emitted.get(key, 0) + 1
    rec = {}
    for fw in r.fit_warnings:
        rec[fw.category] = rec.get(fw.category, 0) + getattr(fw, "count", 1)
    print(f"   {tag}: emitted {emitted}; recorded {rec}; records {[repr(fw)[:120] for fw in r.fit_warnings][:3]}")
    verdict(set(emitted) == set(rec) and all(rec[k] >= 1 for k in rec), f"D {tag}",
            "(every package warning kind emitted is recorded)" if emitted else "(no package warning emitted)")

print("== E BackdoorMeanContrast fields")
for tag, df, dkw, est, want in [
    ("ey_obs", base, {}, NaturalCourseMean(), dict(reference=None, intermediate=None)),
    ("PAR ref=0", base, {}, PopulationAttributableRisk(reference=0), dict(reference=0, intermediate=None)),
    ("PAF ref=1", base, {}, PopulationAttributableFraction(reference=1), dict(reference=1, intermediate=None)),
    ("CDE Z 0/1 z=1", cde, dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0), dict(intermediate=1.0)),
    ("CDE Z 1/2 z=1 (lower level)", cde.assign(Z=cde.Z + 1), dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0), dict(intermediate=0.0)),
    ("CDE Z 1/2 z=2 (upper level)", cde.assign(Z=cde.Z + 1), dict(intermediate="Z"), ControlledDirectEffect(intermediate=2.0), dict(intermediate=1.0)),
    ("known ATE", base, KNOWN, ATE(), dict(intermediate=None)),
]:
    try:
        f = study(df, **dkw).identify(est).functional
        got = {k: getattr(f, k) for k in want}
        ok = type(f).__name__ == "BackdoorMeanContrast" and all(
            (got[k] == v) if v is not None else got[k] is None for k, v in want.items())
        verdict(ok, f"E {tag}", f"target={f.target} axis={f.axis} {got}")
    except Exception as e:
        verdict(False, f"E {tag}", f"{type(e).__name__}: {str(e)[:140]}")

print("== F global state")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from threadpoolctl import threadpool_info
def snap():
    rc = {k: v for k, v in matplotlib.rcParams.items() if k != "backend"}
    return (repr(sorted(rc.items(), key=lambda kv: kv[0])), repr([(d["internal_api"], d["num_threads"]) for d in threadpool_info()]),
            repr(np.random.get_state()[1][:5]), repr(warnings.filters[:10]), matplotlib.get_backend())
before = snap()
r = study(miss, missingness="D").identify(PopulationAttributableRisk(reference=0)).estimate(
    outcome_learner=LR, treatment_learner=LR, missingness_learner=LR, random_state=1, n_jobs=2)
fig = r.plot(); plt.close("all")
r2 = study(cde, intermediate="Z").identify(ControlledDirectEffect(intermediate=1.0)).estimate(
    outcome_learner=LR, treatment_learner=LR, intermediate_learner=LR, random_state=1, cross_fit=False)
r2.summary(); r2.to_frame()
after = snap()
for name, a, b in zip(("rcParams", "thread pools", "NumPy RNG", "warning filters", "backend"), before, after):
    verdict(a == b, f"F {name} unchanged")

print("== G route edges")
def edge(tag, df, dkw, est, **ekw):
    try:
        r = study(df, **dkw).identify(est).estimate(outcome_learner=LR, treatment_learner=LR,
            missingness_learner=LR, intermediate_learner=LR, random_state=2, **ekw)
        fr = r.to_frame()
        print(f"   RAN   {tag}: psi={fr['psi'].round(4).tolist()} support={fr['support'].tolist()}")
        return "ran", fr
    except Exception as e:
        mod = type(e).__module__
        print(f"   RAISE {tag}: {type(e).__name__} ({mod}): {str(e)[:160]}")
        return ("named" if mod.startswith("cleverly") else "raw"), None
m0 = miss.copy(); m0.loc[m0.A == 0, "D"] = 0; m0.loc[m0.A == 0, "Y"] = np.nan
for est in (NaturalCourseMean(), PopulationAttributableRisk(reference=0), ATE()):
    for cf in (False, True):
        k, _ = edge(f"no respondent in arm 0, {type(est).__name__} cf={cf}", m0, dict(missingness="D"), est, cross_fit=cf)
        verdict(k == "named", f"G no respondent in arm 0 {type(est).__name__} cf={cf}", "(named refusal)")
c0 = cde.copy(); c0.loc[c0.A == 0, "Z"] = 0
for zz in (0.0, 1.0):
    for cf in (False, True):
        k, _ = edge(f"Z=1 absent in arm 0, CDE z={zz} cf={cf}", c0, dict(intermediate="Z"), ControlledDirectEffect(intermediate=zz), cross_fit=cf)
        ok = k == "named" if zz == 1.0 else k in ("ran", "named")
        verdict(ok, f"G Z=1 absent in arm 0 z={zz} cf={cf}", "(z=1 needs a named refusal; z=0 is identified)")
for est in (NaturalCourseMean(), PopulationAttributableRisk(reference=0)):
    k, fr = edge(f"known mechanism + missing outcome {type(est).__name__}", miss, dict(missingness="D", **KNOWN), est, cross_fit=True)
    verdict(k in ("ran", "named"), f"G known + missing {type(est).__name__}")

print(f"\n{len(fails)} failure(s): {fails}")
