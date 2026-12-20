"""Paired planning only. Read briefs/A-availability.md before dispatch."""
import hashlib
import inspect
import json
import os
import platform
import subprocess
import sys
import warnings
from importlib import metadata
from pathlib import Path

import cleverly as c
import numpy as np
import pandas as pd

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
MODE, KIND, REV, ROOT = sys.argv[1:]
SEED = 72115173 if MODE == "runtime" else 72115197
ROOT = Path(ROOT).resolve()
PKG = Path(c.__file__).resolve().parent
METHODS = dict(tmle="TMLEMethod", collaborative_tmle="CollaborativeTMLEMethod",
               drtmle="DRTMLEMethod", adaptive_iptw="AdaptiveIPTWMethod", ep="EPMethod",
               riesz_tmle="RieszTMLEMethod", sdr="SDRMethod", ipsi="IPSIMethod",
               gcomp="GComputationMethod", ipw="IPWMethod",
               parametric_gformula="ParametricGFormulaMethod", atmle="AdaptiveTMLEMethod")
CODES = {"invalid_declaration", "different_estimand", "implementation_gap",
         "inference_gap", "api_redirection"}
UV = ("u", "v")
ARMS = dict(never=0, always=1)
issues = []
labels = []
index = {}
inputs = hashlib.sha256()


def git(folder, *args):
    return subprocess.check_output(["git", "-C", folder, *args]).decode().strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity(frame):
    return hashlib.sha256(frame.to_csv(index=True, lineterminator="\n").encode()).hexdigest()


def emit(case, **data):
    print(json.dumps(dict(case=case, **data), allow_nan=False,
                     default=lambda x: x.item() if isinstance(x, np.generic) else str(x)), flush=True)


class StopFit(BaseException):
    pass


def guard(frame, event, arg):
    if event != "call":
        return
    name = frame.f_code.co_name
    if name not in {"estimate", "fit", "partial_fit", "fit_predict", "fit_transform",
                    "fit_panel", "fit_data", "fit_learner", "refit", "rank_exposures"}:
        return
    module = frame.f_globals.get("__name__", "")
    if module in {"__main__", __name__} or module.startswith(("sklearn.", "catboost.", "lightgbm.",
            "xgboost.", "cleverly.estimators.", "cleverly.learners.", "cleverly.longitudinal.",
            "cleverly.survival.", "cleverly.riesz.", "cleverly.study", "cleverly.exposure_ranking")):
        raise StopFit(module + "." + name)


def fit():
    raise AssertionError("guard failed")


def fresh():
    rng = np.random.default_rng(SEED)
    n = 960
    f = pd.DataFrame({"id": np.arange(n)})
    for k in ("A", "B", "Y", "L", "M", "Z", "Y1", "Y2", "trial"):
        f[k] = rng.integers(0, 2, n)
    for k in ("u", "v", "W"):
        f[k] = rng.uniform(-1., 1., n)
    f["score_a"], f["score_b"] = .3*f.u, .4*f.v
    f["real"] = f.u + f.v + .35*f.Y
    f["p0"] = f["p1"] = .5
    f["pi"] = .7
    f["C"] = (rng.random(n) < .7).astype(int)
    f["D"] = (rng.random(n) < .8).astype(int)
    f["A3"] = rng.integers(0, 3, n)
    f["d"], f["d2"] = rng.uniform(1., 3., (2, n))
    f["psu"] = f.id % 32
    f["stratum"] = f.psu // 2
    f["w"] = rng.uniform(1., 1.5, n)
    f["t"] = np.minimum(4, rng.integers(1, 9, n))
    f["e"] = ((f.t < 4) | (rng.random(n) < .16)).astype(int)
    f["event"] = f.e * rng.integers(1, 3, n)
    return f


def preflight():
    if not (__debug__ and sys.flags.isolated):
        raise RuntimeError("requires assertions and an isolated interpreter")
    assert MODE in ("runtime", "map") and KIND in ("wheel", "source")
    assert git(".", "rev-parse", "HEAD") == REV and git(ROOT, "rev-parse", "HEAD") == PIN
    assert not git(ROOT, "status", "--porcelain")
    assert metadata.version("cleverly") == "0.2.11"
    if KIND == "source":
        assert PKG == ROOT / "src/cleverly"
    else:
        assert PKG.parent.name == "site-packages" and not PKG.is_relative_to(ROOT)
        assert PKG.is_relative_to(Path(sys.prefix).resolve())
    threads = {k: os.environ[k] for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
               "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "POLARS_MAX_THREADS")}
    assert set(threads.values()) == {"1"}
    with Path(f"runs/A-narration/{KIND}.jsonl").open(encoding="utf8") as prior:
        old = json.loads(next(prior))
    files = {s: digest(PKG / s) for s in ("study.py", "methods.py", "riesz/adapters.py")}
    assert old["install"] == KIND and old["pin"] == PIN and old["source_files"] == files
    assert old["hash"] != BASE_HASH and old["seed"] != SEED
    changed = BASE.copy()
    changed.loc[0, "A"] ^= 1
    assert identity(changed) != BASE_HASH
    assert sys.getprofile() is None
    sys.setprofile(guard)
    try:
        fit()  # Synthetic sentinel only.
    except StopFit as exc:
        assert str(exc) == __name__ + ".fit"
    else:
        raise AssertionError("sentinel missed")
    sys.setprofile(guard)
    guides = {s: digest(ROOT / "docs/user-guide" / (s + ".md")) for s in
              ("settings", "run-time-and-memory", "trial-with-external-data", "capabilities")}
    emit("identity", revision=REV, mode=MODE, pin=PIN, install=KIND, package=PKG.parts[-2:],
         checkout_guides=guides,
         source_files=files, guard="tripped on sentinel", threads=threads, seed=SEED,
         hash=BASE_HASH, changed_hash=identity(changed), n=len(BASE), python=platform.python_version(),
         versions={k: metadata.version(k) for k in ("cleverly", "numpy", "pandas", "scipy", "scikit-learn")})


def refusal(r):
    if r is None:
        return None
    return dict(code=r.reason.value, condition=r.condition, alternative=r.alternative,
                roadmap=r.roadmap, message=r.message())


def failure(exc):
    r = getattr(exc, "refusal", None)
    return dict(exception=type(exc).__name__, typed=isinstance(exc, c.CleverlyError),
                message=str(exc), refusal=refusal(r))


def plan(p):
    return dict(result=type(p).__name__, planned=isinstance(p, c.PlannedFits),
                total=p.total_fits, candidates=p.total_candidate_fits, exact=p.exact,
                multipliers=p.multipliers, searches=getattr(p, "searches", None),
                threads=getattr(p, "threads", None),
                unpreviewed=getattr(p, "unpreviewed", None), peak_bytes=getattr(p, "peak_bytes", None),
                roles=[(r.role, r.fits) for r in p.rows])


def attempt(call):
    try:
        return call()
    except Exception as exc:
        return failure(exc)


def outcome(value):
    if value.get("planned"):
        return value["total"]
    return value.get("exception", "inspect")


def summarize(label, result):
    inputs.update((label + " " + result.get("input_hash", BASE_HASH) + "\n").encode())
    if "methods" in result:
        by_name = result["methods"]
        index[label] = dict(
            available=[r["method"] for r in result["records"] if r["available"]],
            conditional=[r["method"] for r in result["records"] if r["only"]],
            mismatch=[name for name, row in by_name.items() if not row["match"]],
            controls_ok=all(result["checks"].values()) and not any(result["controls"].values()),
            settings={k: outcome(v) for k, v in result["settings"].items()})
    elif "output" in result:
        index[label] = [result.get("stage"), outcome(result["output"])]
    elif "rejection" in result:
        index[label] = outcome(result["rejection"])
    else:
        index[label] = outcome(result)


def run_case(label, op):
    assert sys.getprofile() is guard and label not in labels
    labels.append(label)
    f = BASE.copy(deep=True)
    assert identity(f) == BASE_HASH
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        result = attempt(lambda: op(f))
        unchanged = identity(f) == BASE_HASH
        if "exception" in result or not unchanged:
            issues.append(label)
        summarize(label, result)
        emit(label, observed=result, unchanged=unchanged,
             warnings=[[w.category.__name__, str(w.message)] for w in seen])
        assert unchanged and sys.getprofile() is guard


def point(outcome="Y", treatment="A", adjustment=UV, **kw):
    return c.PointTreatment(outcome=outcome, treatment=treatment, adjustment=adjustment, **kw)


def dose(**kw):
    return point(treatment="d", treatment_kind="continuous", **kw)


def curve():
    from cleverly.dose_response import DoseResponse
    return c.DoseResponseCurve(DoseResponse(doses=[1.5, 2.5], bandwidths=[.3], support=(1., 3.)))


def trial():
    return c.TrialWithExternalData(outcome="Y", treatment="A", adjustment=UV, source="trial")


def identify(f, design, target):
    return c.CausalStudy(f, design=design).identify(target)


def runtime(f, design, target, method, spelling, kwargs):
    record = dict(method=method, spelling=spelling, values=kwargs, stage="identify")
    try:
        effect = identify(f, design(), target())
        if spelling == "object":
            record["stage"] = "runtime"
            settings = c.Runtime(random_state=SEED, **kwargs)
            record["stage"] = "method"
            obj = getattr(c, METHODS[method])(runtime=settings)
            record["effective"] = {k: getattr(obj.runtime, k) for k in
                                   ("random_state", "max_memory_bytes", "n_jobs", "threads_per_fit")}
            record["stage"] = "object_plan"
            p = effect.planned_fits(method=obj)
        else:
            record["stage"] = "keyword_plan"
            p = effect.planned_fits(method=method, random_state=SEED, **kwargs)
        record.update(stage="returned", output=plan(p))
    except Exception as exc:
        record["output"] = failure(exc)
    return record


def runtime_cases():
    for axis, design, target, method in [
        ("point", point, c.ATE, "tmle"), ("riesz", point, c.ATE, "riesz_tmle"),
        ("wide_riesz", wide, contrast, "riesz_tmle"),
        ("trial", trial, lambda: c.TrialATE(population="trial"), "atmle"), ("dose", dose, curve, "tmle"),
    ]:
        settings = dict(default={}, budget=dict(max_memory_bytes=1 << 30))
        if axis == "trial":
            settings.update(jobs=dict(n_jobs=4), threads=dict(threads_per_fit=1),
                            both=dict(n_jobs=4, threads_per_fit=1))
        if axis == "point":
            settings["invalid"] = dict(max_memory_bytes=-7)
        for name, kw in settings.items():
            for spelling in ("object", "keyword"):
                label = f"{axis}/{name}/{spelling}"
                run_case(label, lambda f: runtime(f, design, target, method, spelling, kw))


def catalogue_row(r):
    return dict(method=r.name, available=r.available, only=r.only, reason=r.reason,
                reason_code=None if r.refusal is None else r.refusal.reason.value)


def compare_table(table, expected):
    return (list(table.columns) == ["method", "available", "only", "reason_code", "reason"]
            and table.astype(object).where(table.notna(), None).to_dict("records") == expected)


def agrees(record, target, output):
    if record.available:
        if record.only is None:
            return output.get("planned") is True
        return output.get("typed") is True
    r = refusal(record.refusal)
    if r is None:
        return False
    prefix = f"method {record.name!r} cannot estimate {type(target).__name__}: "
    return (output.get("exception") == "CapabilityError" and output["typed"]
            and output["refusal"] == dict(r, condition=prefix+r["condition"], message=prefix+r["message"])
            and output["message"] == output["refusal"]["message"])


def preview(effect, method, **kw):
    return attempt(lambda: plan(effect.planned_fits(method=method, random_state=SEED, **kw)))


def inspect_route(f, config, extras, negative):
    try:
        design, target = config(f)
        effect = identify(f, design, target)
    except Exception as exc:
        if not negative:
            raise
        return dict(negative=True, stage="declare_or_identify", rejection=failure(exc))
    records = effect.available_methods()
    expected = [catalogue_row(r) for r in records]
    table = records.to_frame()
    by_name = {r.name: r for r in records}
    checks = dict(unique=len(records) == len(by_name), names=set(by_name) == set(METHODS),
                  frame=compare_table(table, expected),
                  consistent=all((r.available and r.refusal is None and r.reason is None)
                         or (not r.available and r.only is None and r.refusal is not None
                             and r.refusal.reason.value in CODES and r.reason == r.refusal.message())
                         for r in records))
    controls = {}
    if not negative:
        controls["drop"] = compare_table(table.iloc[1:], expected)
        for field, value in [("method", "unknown"), ("available", not bool(table.iloc[0].available)),
                             ("only", "bogus"), ("reason_code", "bogus"), ("reason", "bogus")]:
            changed = table.copy()
            changed.loc[changed.index[0], field] = value
            controls[field] = compare_table(changed, expected)
    plans = {}
    for name in dict.fromkeys([*METHODS, *by_name]):
        output = preview(effect, name)
        r = by_name.get(name)
        match = None if r is None else agrees(r, target, output)
        plans[name] = dict(plan=output, match=match, declared=None if r is None else refusal(r.refusal))
    if not negative:
        for r in records:
            if not r.available and r.refusal is not None:
                original = plans[r.name]["plan"]
                if original.get("refusal") is not None:
                    for field in ("code", "condition", "alternative", "roadmap", "message"):
                        changed = dict(original, refusal={**original["refusal"], field: "bogus"})
                        controls["refusal_" + field] = agrees(r, target, changed)
                    break
    settings = {label: attempt(lambda: run(effect)) for label, run in extras.items()}
    return dict(negative=negative, stage="catalogue", design=type(design).__name__,
                target=type(target).__name__, checks=checks, controls=controls,
                records=expected, methods=plans, settings=settings)


def declare(label, config, *, extras=None, prepare=None, negative=False):
    def call(f):
        data = prepare(f) if prepare else f
        before = identity(data)
        value = attempt(lambda: inspect_route(data, config, extras or {}, negative))
        value.update(input_hash=before, input_rows=len(data), input_unchanged=identity(data) == before)
        if not value["input_unchanged"]:
            emit("mutation", label=label, detail=value)
            raise StopFit("derived frame changed")
        return value
    run_case(label, call)


def named(name, **kw):
    return lambda e: preview(e, name, **kw)


def custom(name, **kw):
    return lambda e: preview(e, getattr(c, METHODS[name])(**kw))


def objects(*names):
    return {name + "_object": custom(name) for name in names}


def brr(f):
    from scipy.linalg import hadamard
    signs = hadamard(32)[1:17, :][f.stratum.to_numpy()]
    paired = (f.psu.to_numpy() % 2)[:, None] == (signs < 0)
    return f.join(pd.DataFrame(paired * (2*f.w.to_numpy())[:, None], columns=BRR))


BRR = tuple(f"survey{i}" for i in range(32))


def wide(outcome="Y", **kw):
    return c.LongitudinalTreatment(outcome=outcome, baseline=UV, time_varying=((), ("L",)),
                                   **dict({"treatment": ("A", "B")}, **kw))


def contrast(**kw):
    return c.RegimeContrast(ARMS.copy(), reference="never", **kw)


def horizon(*times):
    return contrast(horizons=times)


def visit_data(f):
    # A LongPanel with one terminal outcome repeats that value across visits.
    return pd.concat([f.assign(time=1, L=f.Z, Y=f.Y2),
                      f.assign(time=2, A=f.B, Y=f.Y2)], ignore_index=True).sort_values(["id", "time"])


def event_data(f):
    return f.assign(Y2=np.maximum(f.Y1, f.Y2),
                    relapse1=((f.event == 1) & (f.t <= 2)).astype(int),
                    relapse2=(f.event == 1).astype(int),
                    death1=((f.event == 2) & (f.t <= 2)).astype(int),
                    death2=(f.event == 2).astype(int))


def survival(*, grid=(1, 2, 3, 4), competing=False, **kw):
    if competing:
        kw.update(causes={1: "relapse", 2: "death"})
    return c.TimeToEvent(time="t", event="event" if competing else "e", treatment="A",
                         baseline=UV, grid=grid, **kw)


def duration(plan, horizon, covariates):
    n = len(covariates)
    return np.column_stack((np.ones(n), np.full(n, {"never": 0, "early": 1, "always": 2}[plan])))


def routes():
    from cleverly.bases import Linear, Modifiers, Cosine, Sieve
    from cleverly.interventions import (DoseQuantile, Incremental, JointPolicy, LearnedRule,
                                         Rule, Shift, Static, Stochastic, Support)
    from cleverly.longitudinal import DynamicRegimen, Separable
    from cleverly.msm import MSM
    from cleverly.riesz import AnalyticRepresenter, DirectRiesz
    from sklearn.linear_model import LogisticRegression

    def modifiers():
        return Modifiers(["u"], domains={"u": (-1., 1.)})

    def known():
        return (Static(0, name="none"), Static(1, name="all"),
                Rule(lambda x: (x["u"] > 0).astype(float), name="positive", rule_kind="known"),
                Stochastic(lambda x: np.tile([.43, .57], (len(x), 1)), name="draw", density_kind="known"))

    def shifts():
        return c.ModifiedTreatmentPolicyEffect((Shift(0., cap=None), Shift(.17, cap=2.7)))

    def missing(f):
        return f.assign(Y=f.Y.where(f.D == 1))

    def med(treatment="A", **kw):
        return c.MediatedTreatment(outcome="Y", treatment=treatment, adjustment=UV, mediators=("M",), **kw)

    def odds():
        return c.IncrementalMean([Incremental(2.)])

    def odds_effect():
        return c.IncrementalEffect([Incremental(1.), Incremental(2.)])

    def multi():
        return Incremental({0: 1., 1: 2., 2: .5})

    def repeated():
        return wide(c.Repeated(["Y1", "Y2"]))

    def representers():
        return dict(analytic=lambda e: preview(e, "riesz_tmle", representer=AnalyticRepresenter()),
                    direct=lambda e: preview(e, "riesz_tmle", representer=DirectRiesz()),
                    no_split=named("riesz_tmle", cross_fit=False))

    derivative = lambda: c.CollaborativeTMLEMethod(strategy="derivative", lambdas=(.027, .014))
    hazard = named("tmle", survival_model="hazard", targeting="one_step")
    long_objects = objects("tmle", "sdr", "gcomp", "ipw", "parametric_gformula", "riesz_tmle")
    point_options = dict(
        **objects("tmle", "adaptive_iptw", "collaborative_tmle", "drtmle", "riesz_tmle"),
        **representers(), bad_name=named("not_a_method"), default=named(None),
        explicit=lambda e: preview(e, c.TMLEMethod(
            models=c.ModelSpec(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression()),
            cross_fitting=c.CrossFitting(n_folds=4), targeting=c.Targeting(max_iter=19),
            inference=c.Inference(alpha=.1))),
        flat=named("tmle", outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                   n_folds=4, max_iter=19, alpha=.1))

    for target in ("CounterfactualMean", "ATE", "RiskRatio", "OddsRatio", "ATT", "ATC",
                   "NaturalCourseMean", "PopulationAttributableRisk", "PopulationAttributableFraction"):
        declare(target, lambda f: (point(), getattr(c, target)()),
                extras=point_options if target == "ATE" else {})
    declare("three_arms", lambda f: (point(treatment="A3"), c.ATE(reference=0)))
    declare("known_plans", lambda f: (point(), c.RegimeMean(known())))
    declare("known_contrast", lambda f: (point(), c.RegimeContrast(known(), reference="none")))
    declare("point_msm", lambda f: (point(), c.MSMProjection(MSM.linear(modifiers=("u",)))))
    declare("dose_msm", lambda f: (dose(), c.MSMProjection(MSM.linear(doses=(1.25, 2., 2.75)))))
    declare("missing_msm", lambda f: (dose(missingness="D"),
            c.MSMProjection(MSM.linear(doses=(1.25, 2., 2.75)))), prepare=missing, negative=True)
    for target in ("LearnedRuleValue", "OptimalRuleValue", "LearnedRuleContrast", "OptimalRuleContrast"):
        declare(target, lambda f: (point(), getattr(c, target)(
            **({"against": (Static(1),)} if target.endswith("Contrast") else {}))))
    declare("ep_rule", lambda f: (point(), c.LearnedRuleValue(rule=LearnedRule(loss="ep", modifiers=modifiers()))))
    declare("shift", lambda f: (dose(), c.ModifiedTreatmentPolicy((Shift(.17, cap=2.7),))))
    declare("shift_effect", lambda f: (dose(), shifts()), extras=representers())
    declare("shift_support", lambda f: (dose(treatment_support=Support(1., 3.)),
                                         c.ModifiedTreatmentPolicy((Shift(.17, cap=2.7),))))
    declare("shift_tuned", lambda f: (dose(), c.ModifiedTreatmentPolicy((
        Shift(.17, cap=DoseQuantile(.9), target="population"),))))
    declare("vector", lambda f: (point(treatment=("d", "d2"), continuous_treatment=("d", "d2")),
        c.ModifiedTreatmentPolicy((JointPolicy("raise", components={
            "d": Shift(.1, cap=None), "d2": Shift(-.1, cap=None)}, policy_kind="known"),))))
    declare("odds", lambda f: (point(), odds()))
    declare("odds_effect", lambda f: (point(), odds_effect()))
    declare("odds_three", lambda f: (point(treatment="A3"), c.IncrementalMean([multi()])))
    declare("scalar_three", lambda f: (point(treatment="A3"), odds()), negative=True)
    declare("dose_response", lambda f: (dose(), curve()))
    declare("discrete_curve", lambda f: (point(), curve()), negative=True)
    declare("fixed_curve", lambda f: (point(), c.ConditionalContrast(modifiers(), model=Linear(["u"]))),
            extras=dict(oat=custom("collaborative_tmle", strategy="oat", oat_design="per_arm")))
    declare("ep_curve", lambda f: (point(), c.ConditionalContrast(modifiers())),
            extras=dict(**objects("ep"), sieve=lambda e: preview(e, c.EPMethod(
                            sieve=Sieve(Cosine(["u"], 6), size=3))),
                        no_split=named("ep", cross_fit=False)))
    declare("interventional", lambda f: (med(), c.InterventionalMediation()))
    declare("intermediate_mediation", lambda f: (med(intermediate_confounder="Z"), c.InterventionalMediation()))
    declare("natural", lambda f: (med(), c.NaturalMediation()))
    declare("odds_mediation", lambda f: (med(), c.IncrementalMediation([Incremental(2.)])))
    declare("odds_mediation_three", lambda f: (med("A3"), c.IncrementalMediation([multi()])), negative=True)
    declare("known_chances", lambda f: (point(treatment_probabilities={0: "p0", 1: "p1"}), c.ATE()))
    declare("phase_two", lambda f: (point(adjustment=("u", "v", "W"), phase_two="C",
            phase_one=("u", "v", "Y"), sampling_probability="pi"), c.ATE()),
            prepare=lambda f: f.assign(A=f.A.where(f.C == 1), W=f.W.where(f.C == 1)),
            extras=dict(full=named("tmle", cross_fit=False)))
    declare("case_control", lambda f: (point(case_control=c.CaseControl(prevalence=.45)), c.ATE()),
            extras=dict(full=named("tmle", cross_fit=False)))
    declare("missing", lambda f: (point(missingness="D"), c.ATE()), prepare=missing, extras=representers())
    declare("missing_shift", lambda f: (dose(missingness="D"), shifts()), prepare=missing,
            extras=dict(**representers(), full=named("tmle", cross_fit=False)))
    declare("controlled", lambda f: (point(intermediate="Z"), c.ControlledDirectEffect(intermediate=1)))
    declare("real_outcome", lambda f: (point(outcome="real"), c.ATE()),
            extras={f"{m}_{key}": named(m, **kw) for m in ("tmle", "collaborative_tmle", "drtmle")
                    for key, kw in [("bounds", dict(q_bounds=(-3., 3.))), ("full", dict(cross_fit=False))]})
    declare("cluster", lambda f: (point(cluster="psu"), c.ATE()),
            extras=dict(derivative=lambda e: preview(e, derivative())))
    declare("replicates", lambda f: (point(cluster="psu", weights="w",
            replicates=c.ReplicateDesign(columns=BRR, type="BRR", strata="stratum", degf=16)), c.ATE()),
            prepare=brr, extras=dict(linearized=lambda e: preview(e, c.TMLEMethod(
                                         inference=c.Inference(replicate_variance="linearized"))),
                                     derivative=lambda e: preview(e, derivative())))
    declare("wide_mean", lambda f: (wide(), c.RegimeMean(ARMS.copy())), extras=representers())
    declare("wide_contrast", lambda f: (wide(), contrast()),
            extras=dict(**long_objects, **representers(), default=named(None),
                        weighted=lambda e: preview(e, "riesz_tmle", representer=AnalyticRepresenter(),
                                                   submodel="weighted")))
    declare("wide_rule", lambda f: (wide(), c.RegimeContrast(
        {"never": 0, "rule": DynamicRegimen("rule", (1, lambda h: (h["L"] > 0).astype(int)),
                                           rule_kind="known")}, reference="never")), extras=representers())
    declare("wide_dropout", lambda f: (wide(censoring=("C1", "C2")), contrast()),
            prepare=lambda f: f.assign(C1=1, C2=f.D, Y=f.Y.where(f.D == 1)), extras=representers())
    declare("wide_msm", lambda f: (wide(), c.MSMProjection(
        MSM(design=duration, terms=("intercept", "times"), design_kind="known"),
        regimens=dict(never=0, early=(1, 0), always=1))))
    declare("wide_real", lambda f: (wide(), contrast()), prepare=lambda f: f.assign(L=f.W),
            extras=dict(normal=custom("parametric_gformula", covariate_types={"L": "normal"})))
    declare("wide_dose", lambda f: (wide(treatment=("d", "d2"), continuous_treatment=("d", "d2")),
            c.RegimeContrast({"low": (1.4, 1.4), "high": (2.6, 2.6)}, reference="low")))
    declare("wide_odds", lambda f: (wide(), odds()), extras=objects("ipsi"))
    declare("wide_odds_effect", lambda f: (wide(), odds_effect()))
    declare("repeated", lambda f: (repeated(), contrast()), extras=objects("sdr"))
    declare("repeated_odds", lambda f: (repeated(), odds()), extras=objects("ipsi"))
    declare("panel", lambda f: (c.LongPanel(unit="id", time="time", treatment="A", baseline=UV,
            time_varying=["L"], outcome="Y"), contrast()), prepare=visit_data)
    declare("grid", lambda f: (survival(), horizon(2, 4)),
            extras=dict(**objects("collaborative_tmle", "drtmle"), hazard=hazard))
    declare("exact", lambda f: (survival(grid="continuous"), horizon(2, 4)))
    declare("competing", lambda f: (survival(competing=True), horizon(2, 4)), extras=dict(hazard=hazard))
    declare("elimination", lambda f: (survival(competing=True, eliminate=("death",)), horizon(2, 4)))
    declare("separable", lambda f: (survival(competing=True), c.RegimeContrast(
        {"never": 0, "split": Separable(arms={"relapse": 1, "death": 0}, first="death")},
        reference="never", horizons=(4,))), extras=dict(hazard=hazard))
    declare("wide_event", lambda f: (wide(("Y1", "Y2")), horizon(1, 2)), prepare=event_data)
    declare("wide_causes", lambda f: (wide(dict(relapse=("relapse1", "relapse2"), death=("death1", "death2"))),
            horizon(1, 2)), prepare=event_data)
    declare("trial", lambda f: (trial(), c.TrialATE(population="trial")), extras=dict(**objects("atmle"), default=named(None)))
    declare("pooled", lambda f: (trial(), c.TrialATE(population="pooled")))


def bind(fn, *args, **kwargs):
    signature = inspect.signature(fn)
    names = list(signature.bind(*args, **kwargs).arguments)
    return dict(signature=str(signature), args=names)


def names(f):
    from cleverly.exceptions import RefusalReason
    from cleverly.validation import RefutationCheckpoint
    protocols = ["Estimand", "IdentificationProvider", "EstimationMethod", "CausalResult"]
    return dict(constructors={k: attempt(lambda: getattr(c, v)().name) for k, v in METHODS.items()},
                protocols={k: hasattr(c, k) for k in protocols},
                checkpoint=str(inspect.signature(RefutationCheckpoint)),
                codes=sorted(x.value for x in RefusalReason))


def scores(f):
    effect = identify(f, point(), c.ATE())
    opts = dict(score_kind="external", computed_from=("u",))
    return dict(target=bind(effect.targeting_curve, "score_a", **opts),
                single=bind(effect.assess_score, "score_a", **opts),
                pair=bind(effect.assess_score, "score_a", compare="score_b",
                          compare_computed_from=("v",), **opts),
                omitted_column=attempt(lambda: bind(effect.assess_score, **opts)))


def ranking(f):
    args = dict(outcome="Y", candidates=["A", "B"], covariates=list(UV),
                estimator=c.TMLE(random_state=SEED))
    return dict(run=bind(c.rank_exposures, f, keep_fits=True, **args),
                wrong=attempt(lambda: bind(c.rank_exposures_plan, f, keep_fits=True, **args)),
                plan=plan(c.rank_exposures_plan(f, **args)))


def direct(f, route):
    from cleverly.longitudinal import LTMLE, LearnedRegimen, StructuralNestedMean, BlipProjection
    if route == "learned":
        engine = LTMLE(regimens=LearnedRegimen(), random_state=SEED)
    elif route == "structural":
        engine = StructuralNestedMean(ARMS.copy(), reference="never", random_state=SEED,
                                      blip_features={1: ["u"], 2: ["u", "A"]})
    else:
        engine = BlipProjection(features={1: ["u"], 2: ["L", "A"]}, random_state=SEED)
    kw = dict(outcome="Y", treatment=["A", "B"], baseline=list(UV), time_varying=[[], ["L"]])
    return dict(engine=type(engine).__name__, fit_binding=bind(engine.fit, f, **kw),
                public_planner=callable(getattr(engine, "planned_fits", None)))


def irregular(f):
    from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
    cox = [CoxHazard("main")]
    engine = ContinuousLongitudinalTMLE([2., 6.], regimens=ARMS.copy(), reference="never",
        hazard_library=cox, visit_library=cox, censoring_library=cox, random_state=SEED)
    first = f.assign(start=0., stop=1.5 + f.v, event=0)
    last = f.assign(start=first.stop, stop=np.where(f.e == 1, 5. + 2*f.W, 8.),
                    event=f.e, L=f.Z, A=f.B)
    v = pd.concat([first, last], ignore_index=True).sort_values(["id", "start"])
    v = v[["id", "start", "stop", "event", "A", "u", "L"]].reset_index(drop=True)
    before = identity(v)
    kw = dict(id="id", start="start", stop="stop", event="event", treatment="A",
              baseline=["u"], time_varying=["L"])
    output = attempt(lambda: plan(engine.planned_fits(v, **kw)))
    if identity(v) != before:
        raise StopFit("visit data changed")
    return dict(input_hash=before, input_rows=len(v), input_unchanged=True,
                fit_binding=bind(engine.fit, v, **kw), output=output)


def registry(f):
    from cleverly.assessment import ASSESSMENT_CAPABILITIES
    return dict(static_only=[dict(operation=r.operation, family=r.result_family, methods=r.methods,
                available=r.available, status=r.status.value, execution=r.execution,
                requires=r.requires_arguments, refusal=refusal(r.refusal))
                for r in ASSESSMENT_CAPABILITIES])


def plots(f):
    from cleverly import plotting
    return dict(exports=plotting.__all__, charts=sorted(
        name for name in plotting.__all__ if name not in {"notes", "style", "PALETTE"}
        and callable(getattr(plotting, name))))


BASE = fresh()
BASE_HASH = identity(BASE)


def main():
    preflight()
    try:
        if MODE == "runtime":
            runtime_cases()
        else:
            run_case("names", names)
            routes()
            run_case("scores", scores)
            run_case("ranking", ranking)
            for route in ("learned", "structural", "blip"):
                run_case("direct_" + route, lambda f: direct(f, route))
            run_case("irregular", irregular)
            run_case("assessment", registry)
            run_case("plots", plots)
        assert sys.getprofile() is guard and identity(BASE) == BASE_HASH
    except StopFit as exc:
        emit("stop", last=labels[-1:] or None, reason=str(exc))
        raise
    finally:
        sys.setprofile(None)
    emit("end", cases=len(labels), input_manifest=inputs.hexdigest(), index=index, outer_errors=issues)
    sys.exit(2 if issues else 0)


if __name__ == "__main__":
    main()
