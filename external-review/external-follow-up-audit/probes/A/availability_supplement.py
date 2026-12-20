"""New A declarations only. Dispatch under briefs/A-availability-supplement.md."""
import importlib.util
import json
import sys
from pathlib import Path

import cleverly as c
import numpy as np
import pandas as pd

if not (__debug__ and sys.flags.isolated):
    raise RuntimeError("requires assertions and an isolated interpreter")

# Reuse the paired setup, original strict guard, catalog checks and case writer.
# Importing this file never calls its main. Replace its unbound frame before any API call.
spec = importlib.util.spec_from_file_location("availability", Path(__file__).with_name("availability.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
assert a.MODE == "map" and a.KIND in ("source", "wheel")
SEED = 72116243
N = 1280
COV = ("age_z", "severity")
INTERVAL = (1.25, 2.75)
LABELS = [
    "interior_curve", "interior_object", "interior_budget_object", "interior_budget_keyword",
    "risk_by_visit", "competing_by_visit", "screen_three", "observed_visits",
    "observed_response", "bounded_score", "survey_pooled",
]


def fresh():
    rng = np.random.default_rng(SEED)
    f = pd.DataFrame({"subject": np.arange(N)})
    for k in ("A", "next_A", "status", "flag", "candidate"):
        f[k] = rng.integers(0, 2, N)
    f["age_z"], f["severity"] = rng.uniform(-1., 1., (2, N))
    f["score"] = .3*f.age_z + .55*f.severity + .1*f.status
    f["recorded"] = (rng.uniform(size=N) < .76).astype(int)
    # Evenly spread ranks guarantee observations on each side of the fixed interval.
    f["amount"] = rng.permutation(np.linspace(1.03, 2.97, N))
    f["node1"], f["node2"] = rng.choice([0, 1, 2], size=(2, N), p=[.71, .16, .13])
    f["visit_at"] = rng.choice([.5, 1.25, 1.75, 2.25], N)
    f["end_at"] = rng.choice([3., 4., 5.5, 6.5, 7., 9.], N)
    f["psu"] = f.subject % 32
    f["stratum"] = f.psu // 2
    f["w"] = rng.uniform(.85, 1.3, N)
    return f


def point(outcome="status", **kwargs):
    return c.PointTreatment(outcome=outcome, treatment="A", adjustment=COV, **kwargs)


def dose():
    return c.PointTreatment(outcome="status", treatment="amount", treatment_kind="continuous",
                            adjustment=COV)


def curve():
    from cleverly.dose_response import DoseResponse
    return c.DoseResponseCurve(DoseResponse(doses=(1.65, 2.35), bandwidths=(.22,), support=INTERVAL))


def event_frame(f):
    alive = f.node1 == 0
    d = f[["A", *COV]].copy()
    d["next_A"] = f.next_A.where(alive)
    d["flag"] = f.flag.where(alive)
    for label, code in (("any", None), ("first", 1), ("other", 2)):
        d[label + "_1"] = ((f.node1 > 0) if code is None else (f.node1 == code)).astype(int)
        second = (f.node2 > 0) if code is None else (f.node2 == code)
        d[label + "_2"] = second.astype(float).where(alive)
    later = ["next_A", "flag", "any_2", "first_2", "other_2"]
    assert d.loc[~alive, later].isna().all().all() and d.loc[alive, later].notna().all().all()
    for j, at_risk in (("1", d), ("2", d.loc[alive])):
        assert (at_risk["first_" + j] + at_risk["other_" + j] == at_risk["any_" + j]).all()
        assert all(at_risk[key + "_" + j].sum() > 0 for key in ("first", "other"))
    return d


def event_question(competing):
    outcome = (dict(primary=("first_1", "first_2"), competing=("other_1", "other_2"))
               if competing else ("any_1", "any_2"))
    design = c.LongitudinalTreatment(outcome=outcome, treatment=("A", "next_A"),
                                     baseline=COV, time_varying=((), ("flag",)))
    return design, c.RegimeMean({"standard": 0, "intensive": 1}, horizons=(1, 2))


def screening(f):
    from cleverly.estimators import TMLE
    from sklearn.linear_model import LogisticRegression
    opts = dict(outcome="status", candidates=["A", "flag", "candidate"], covariates=list(COV),
                estimator=TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                               cross_fit=False, random_state=SEED))
    return dict(run_binding=a.attempt(lambda: a.bind(c.rank_exposures, f, keep_fits=True, **opts)),
                wrong=a.attempt(lambda: a.bind(c.rank_exposures_plan, f, keep_fits=True, **opts)),
                output=a.plan(c.rank_exposures_plan(f, **opts)))


def irregular(f):
    from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
    first = f.assign(start=0., stop=f.visit_at, failure=0)
    last = f.assign(start=f.visit_at, stop=f.end_at, failure=(f.end_at < 9.).astype(int),
                    flag=f.candidate, A=f.next_A)
    cols = ["subject", "start", "stop", "failure", "A", *COV, "flag"]
    d = pd.concat([first[cols], last[cols]], ignore_index=True)
    d = d.sort_values(["subject", "start"]).reset_index(drop=True)
    early = [int(((f.A == b) & (f.next_A == b) & (f.end_at <= 4.5)).sum()) for b in (0, 1)]
    assert min(early) > 0 and (d.stop > d.start).all()
    before = a.identity(d)
    cox = [CoxHazard("main")]
    engine = ContinuousLongitudinalTMLE([4.5, 7.5], regimens={"standard": 0, "intensive": 1},
        reference="standard", hazard_library=cox, visit_library=cox, censoring_library=cox,
        random_state=SEED)
    kw = dict(id="subject", start="start", stop="stop", event="failure", treatment="A",
              baseline=list(COV), time_varying=["flag"])
    planner = getattr(engine, "planned_fits", None)
    result = dict(early_by_arm=early, input_rows=len(d), input_hash=before,
                  planner=callable(planner), binding=a.bind(engine.fit, d, **kw))
    if callable(planner):
        result["output"] = a.attempt(lambda: a.plan(planner(d, **kw)))
    if a.identity(d) != before:
        raise a.StopFit("visit input changed")
    result["input_unchanged"] = True
    return result


def remedies(f, design, choices):
    before = a.identity(f)
    study = c.CausalStudy(f, design=design)
    effect = study.identify(c.ATE())
    rows = effect.available_methods()
    targeted = [a.catalogue_row(r) for r in rows if r.name in {m for m, _ in choices.values()}]
    out = {key: a.attempt(lambda: call(effect)) for key, (_, call) in choices.items()}
    if a.identity(f) != before:
        raise a.StopFit("settings input changed")
    return dict(input_hash=before, input_unchanged=True, records=targeted, remedies=out,
                study_has_catalog=callable(getattr(study, "available_methods", None)),
                effect_has_catalog=callable(getattr(effect, "available_methods", None)))


def observed(f):
    return remedies(f.assign(status=f.status.where(f.recorded == 1)), point(missingness="recorded"), {
        "per_arm": ("collaborative_tmle", a.custom("collaborative_tmle", strategy="oat",
                                                  oat_design="per_arm")),
        "no_split": ("drtmle", a.custom("drtmle", cross_fitting=c.CrossFitting(enabled=False))),
    })


def bounded(f):
    return remedies(f, point(outcome="score"), {
        "native": ("riesz_tmle", a.custom("riesz_tmle", targeting=c.RieszTargeting(q_bounds=(-1., 1.)))),
        "flat": ("riesz_tmle", a.named("riesz_tmle", q_bounds=(-1., 1.))),
    })


def survey(f):
    rep = c.ReplicateDesign(columns=a.BRR, type="BRR", strata="stratum", degf=16)
    return remedies(a.brr(f), point(weights="w", cluster="psu", replicates=rep), {
        "pooled": ("drtmle", a.custom("drtmle", reduced_crossfit="pooled")),
    })


a.SEED = SEED
a.BASE = fresh()
a.BASE_HASH = a.identity(a.BASE)
with Path(f"runs/A-availability-resume/map-{a.KIND}.jsonl").open(encoding="utf8") as stream:
    prior = json.loads(next(stream))
assert prior["install"] == a.KIND and prior["pin"] == a.PIN and prior["mode"] == "map"
assert prior["seed"] != SEED and prior["hash"] != a.BASE_HASH
assert a.BASE.amount.min() < INTERVAL[0] < INTERVAL[1] < a.BASE.amount.max()
assert a.BASE.score.abs().max() < 1.
a.preflight()
try:
    # The named default is already in the interior_curve table. Do not repeat it.
    a.declare("interior_curve", lambda f: (dose(), curve()))
    a.run_case("interior_object", lambda f: a.runtime(f, dose, curve, "tmle", "object", {}))
    for spelling in ("object", "keyword"):
        a.run_case("interior_budget_" + spelling, lambda f: a.runtime(
            f, dose, curve, "tmle", spelling, dict(max_memory_bytes=1 << 30)))
    a.declare("risk_by_visit", lambda f: event_question(False), prepare=event_frame)
    a.declare("competing_by_visit", lambda f: event_question(True), prepare=event_frame)
    a.run_case("screen_three", screening)
    a.run_case("observed_visits", irregular)
    a.run_case("observed_response", observed)
    a.run_case("bounded_score", bounded)
    a.run_case("survey_pooled", survey)
    assert sys.getprofile() is a.guard and a.identity(a.BASE) == a.BASE_HASH and a.labels == LABELS
except a.StopFit as exc:
    a.emit("stop", last=a.labels[-1:], reason=str(exc))
    raise
finally:
    sys.setprofile(None)
a.emit("end", cases=len(a.labels), input_manifest=a.inputs.hexdigest(), index=a.index,
       outer_errors=a.issues)
sys.exit(2 if a.issues else 0)
