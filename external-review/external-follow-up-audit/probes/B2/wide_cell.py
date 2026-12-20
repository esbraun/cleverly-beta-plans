"""One process, one fixed customer dataset, one stage. Invoked by wide.py only."""
from collections import Counter
from functools import wraps
import gc
import hashlib
import json
import sys
from pathlib import Path
from time import monotonic
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import psutil
from catboost import CatBoostClassifier, CatBoostRegressor

import cleverly as cl
from cleverly import plotting
from cleverly.bases import Cosine, Modifiers, Sieve
from cleverly.estimators import TMLE
from cleverly.estimators.ep import measured_schedule
from cleverly.interventions.learned import realized_arms


N, STAGE, SCRATCH = int(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
SEED = 119
GAIN_SEED = 917311
MULTIPLIER_SEED = 917312
REFUTE_SEED = 917313
COLS = ["x", *(f"x{i}" for i in range(299))]
ARMS = ("ate[1.0 vs 0.0]", "ate[2.0 vs 0.0]")
BOUNDS = (-22., 23.)
GRID = (.2, .4, .6, .8, 1.)
CAT = dict(iterations=500, depth=6, thread_count=8, random_seed=SEED, verbose=0,
           allow_writing_files=False)
OPTS = dict(n_folds=2, n_jobs=1, random_state=SEED)
START = monotonic()
FITS = 0
FAILURES = []
PROC = psutil.Process()


def emit(event, **data):
    print(json.dumps(dict(event=event, elapsed_s=monotonic()-START,
                          rss=PROC.memory_info().rss, **data), default=str), flush=True)


def check(name, ok, **data):
    emit("check", name=name, ok=bool(ok), **data)
    if not ok:
        FAILURES.append(name)


def metered(fit):
    # Keep the native class, its parameters and its signature. Do not change its inputs.
    @wraps(fit)
    def measured(self, *args, **kwargs):
        global FITS
        FITS += 1
        shape = getattr(args[0] if args else kwargs.get("X"), "shape", None)
        if FITS <= 12 or FITS % 10 == 0:
            emit("cat_start", index=FITS, learner=type(self).__name__, shape=shape)
        start = monotonic()
        result = fit(self, *args, **kwargs)
        if FITS <= 12 or FITS % 10 == 0:
            emit("cat_finish", index=FITS, seconds=monotonic()-start)
        return result
    return measured


def models():
    return dict(outcome_learner=CatBoostRegressor(**CAT),
                treatment_learner=CatBoostClassifier(**CAT))


def forward(name, fn, *args, **kwargs):
    """Record stream and fold settings at the public call boundary."""
    if "estimator" in kwargs:
        estimator = kwargs["estimator"]
        settings = dict(n_folds=estimator.n_folds, n_jobs=estimator.n_jobs,
                        random_state=estimator.random_state, multiplier_seed=kwargs["multiplier_seed"])
    elif name in ("rule_plan", "rule"):
        method = kwargs["method"]
        settings = dict(n_folds=method.cross_fitting.n_folds, n_jobs=method.runtime.n_jobs,
                        random_state=method.runtime.random_state,
                        fold_evaluation=method.cross_fitting.fold_evaluation)
    elif name.startswith("refut") or name.startswith("refits_"):
        settings = kwargs.copy()
    else:
        settings = {key: kwargs[key] for key in OPTS}
    emit("forward", name=name, options=settings)
    return fn(*args, **kwargs)


def step(name, fn, *, refusal=None):
    gc.collect()
    count = FITS
    emit("start", name=name, expected=refusal or "return")
    start = monotonic()
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            result = fn()
        except cl.CleverlyError as exc:
            expected = (refusal is not None and isinstance(exc, cl.CapabilityError)
                        and refusal.lower() in str(exc).lower() and count == FITS)
            emit("refusal", name=name, error=type(exc).__name__, message=str(exc)[:1800],
                 expected=expected)
            if not expected:
                raise
            return None
        else:
            if refusal:
                check(name + "_missing_refusal", False)
            return result
        finally:
            emit("end", name=name, seconds=monotonic()-start, fits=FITS-count,
                 warning_count=len(ws), warnings=Counter(
                     w.category.__name__ + ": " + str(w.message) for w in ws))


def data():
    rng = np.random.default_rng(SEED)
    x = rng.uniform(-1, 1, N)
    a = rng.integers(3, size=N)
    f = pd.DataFrame(rng.normal(size=(N, 299)), columns=COLS[1:],
                     index=rng.permutation(N)+100, copy=False)
    noise = rng.standard_t(3, N)
    f["x"], f["a"], f["score"] = x, a, x
    f["email"], f["sms"] = rng.integers(2, size=N), rng.integers(2, size=N)
    f["y"] = a*(.4+x) + np.clip(noise, -20, 20)
    emit("law", seed=SEED, n=N, p=len(COLS), arms=np.bincount(a).tolist(),
         capped=int((abs(noise)>20).sum()), observed_range=[f.y.min(), f.y.max()],
         population_ate=[.4, .8], conditional_on_X=[float((.4+x).mean()), float((.8+2*x).mean())],
         oracle=.98, cat=CAT, options=OPTS)
    return f, a*(.4+x)+noise


def digest(f):
    # Process one column at a time. Include order, index, names and dtypes.
    h = hashlib.sha256(repr(tuple(zip(f.columns, map(str, f.dtypes)))).encode())
    h.update(f.index.to_numpy().tobytes())
    for col in f.columns:
        h.update(f[col].to_numpy().tobytes())
    return h.hexdigest()


def study(f):
    return cl.CausalStudy(f, design=cl.PointTreatment(
        outcome="y", treatment="a", adjustment=tuple(COLS)))


def effect(s):
    return s.identify(cl.ConditionalContrast(
        Modifiers(["x"], domains={"x": (-1, 1)}), treatment=2, reference=0))


def planned(name, plan_fn, run_fn, expected):
    before = FITS
    plan = step(name+"_plan", plan_fn)
    emit("budget", name=name, fits=plan.total_fits, minimum=plan.min_fits, exact=plan.exact,
         guard_bytes=plan.peak_bytes, expected=expected, text=str(plan.summary())[:2000])
    check(name+"_no_fit_in_plan", before == FITS)
    before = FITS
    result = step(name, run_fn)
    check(name+"_fit_count", FITS-before == expected == plan.total_fits,
          observed=FITS-before, expected=expected)
    return result


def report(r):
    emit("summary", text=str(r.summary())[:6500])
    if STAGE != "ep":
        emit("table", text=r.to_frame().to_string(index=False, max_colwidth=200))


def plot(fn):
    try:
        obj = fn()
        emit("plot", notes=plotting.notes(obj))
    finally:
        plt.close("all")


def same(table, other):
    return table.equals(other) and table.columns.equals(other.columns)


def replay(r):
    path = SCRATCH / "result.joblib"
    r.save(path)
    restored = cl.load(path)
    first, second = r.to_frame(), restored.to_frame()
    altered = second.copy()
    altered.loc[altered.index[0], "psi"] += 1.
    check("replay", same(first, second) and not same(first, altered)
          and str(r.summary()) == str(restored.summary()) and restored.n == r.n,
          artifact_bytes=path.stat().st_size)
    if STAGE == "rule":
        original = realized_arms(r.nuisance.regimes)
        other = realized_arms(restored.nuisance.regimes)
        check("rule_replay", np.array_equal(original, other)
              and not np.array_equal(original, other[::-1]))


def sensitivity(r, target):
    center = float(r[target].psi)
    for strength in (0., .05):
        b = r.sensitivity.omitted_confounding(target, cf_y=strength, cf_d=strength)
        emit("bounds", target=target, strength=strength, center=center,
             estimate=b.psi, lower=b.lower, upper=b.upper)
        check("bounds_"+str(strength), b.psi == center and b.estimand == target and
              (b.lower == center == b.upper if strength == 0. else b.lower < center < b.upper))


def refit_plans(r):
    base = dict(estimand=ARMS[1], random_state=REFUTE_SEED)
    draws = 3 if N == 10_000 else 20
    sample = dict(**base, sample_limit=2_000, n_replicates=draws)
    for label, args, expected in (("full", base, 60), ("sample", sample, 3*draws+1)):
        count = FITS
        name = "refits_"+label
        plan = step(name, lambda: forward(name, r.diagnostics.planned_refits, **args))
        emit("refit_plan", scope=label, refits=plan.total_refits, learners=plan.total_learner_fits,
             table=plan.to_frame().to_string(index=False))
        check(label+"_refits", count == FITS and plan.total_refits == expected
              and plan.total_learner_fits == expected*4, expected=expected)
    return sample, plan


def refute(r):
    sample, plan = refit_plans(r)
    draws = sample["n_replicates"]
    count = FITS
    result = step("refute_sample_only", lambda: forward(
        "refute_sample_only", r.diagnostics.refute, **sample))
    emit("refutation", text=str(result.summary())[:6000], sample=str(result.sample),
         random_state=result.random_state, sample_seed=result.sample.seed if result.sample is not None else None,
         warnings=Counter(str(w) for w in result.refit_warnings),
         tests=[dict(name=t.name, estimates=t.values, original=t.original, passed=t.passed,
                     failures=[str(f) for f in t.failures]) for t in result.tests])
    s = result.sample
    check("sampled_baseline", s is not None and s.applied and s.sampled_units == 2000 and
          s.rows == N and s.full_estimate == r[ARMS[1]].psi and
          all(t.original == s.baseline_estimate and t.estimand == ARMS[1] for t in result.tests))
    counts = {t.name: len(t.values) for t in result.tests}
    wanted = dict.fromkeys(("placebo", "random_common_cause", "subset"), draws)
    check("samples", counts == wanted and dict(counts, placebo=draws-1) != wanted
          and all(not t.failures and np.isfinite(t.values).all() for t in result.tests)
          and FITS-count == plan.total_learner_fits, observed=counts, fits=FITS-count)


def point(s):
    q = s.identify(cl.ATE(reference=0))
    opts = dict(**models(), **OPTS, q_bounds=BOUNDS)
    r = planned("ate", lambda: forward("ate_plan", q.planned_fits, **opts),
                lambda: forward("ate", q.estimate, **opts), 4)
    report(r)
    table = r.to_frame()
    check("arm_rows", r.n == N and tuple(table.estimand) == ARMS
          and tuple(table.estimand[::-1]) != ARMS and np.isfinite(table.psi).all()
          and set(table.support) == {"experimental"},
          expected=[.4, .8], observed=list(table.psi), labels=list(table.support))
    if STAGE == "refute":
        refute(r)
        return
    step("diagnose", lambda: emit("diagnostics", support=str(r.diagnostics.support()),
                                 assessment=str(r.assess().summary())[:5000]))
    step("evalue", r.sensitivity.evalue, refusal="one contrast")
    step("ovb", lambda: sensitivity(r, ARMS[1]))
    step("forest", lambda: plot(lambda: plotting.forest(r)))
    step("save_load", lambda: replay(r))


def ep(s, f):
    q = effect(s)
    opts = dict(method="ep", sieve=Sieve(Cosine(["x"], 12), size=measured_schedule),
                outcome_by_arm=True, q_bounds=BOUNDS, **models(), **OPTS)
    r = planned("ep", lambda: forward("ep_plan", q.planned_fits, **opts),
                lambda: forward("ep", q.estimate, **opts), 8)
    report(r)
    grid = np.array([-.9, -.4, 0., .5, .9])
    pred = r.predict({"x": grid})
    truth = .8 + 2*grid
    emit("ep_grid", x=grid.tolist(), expected=truth.tolist(), estimate=pred.tolist(),
         status=r.status, inference_status=r.inference_status, reason=r.status_reason,
         size=measured_schedule(N))
    direct = r.predict({"x": f.x.to_numpy()})
    check("ep_alignment", len(direct) == N and np.isfinite(pred).all()
          and r.status == "experimental" and np.allclose(direct, r.in_sample)
          and not np.allclose(direct[::-1], r.in_sample))
    step("ep_interval", lambda: r.predict({"x": grid}, interval=True),
         refusal="without confidence intervals")
    step("ep_plot", lambda: plot(r.plot))


def rule(s, f):
    q = s.identify(cl.LearnedRuleValue())
    method = cl.TMLEMethod(models=cl.ModelSpec(**models()), targeting=cl.Targeting(q_bounds=BOUNDS),
        cross_fitting=cl.CrossFitting(n_folds=2, fold_evaluation=True),
        runtime=cl.Runtime(n_jobs=1, random_state=SEED))
    r = planned("rule", lambda: forward("rule_plan", q.planned_fits, method=method),
                lambda: forward("rule", q.estimate, method=method), 4)
    report(r)
    codes = realized_arms(r.nuisance.regimes)
    margin = .4+f.x.to_numpy()
    oracle = 2*np.maximum(0., margin)
    conditional = margin*codes
    arms = r.extra["learned_rule"].arms
    emit("assignments", arms=arms, counts=np.bincount(codes, minlength=3).tolist(),
         held_out_mean=float(conditional.mean()), oracle_X=float(oracle.mean()),
         reversed_mean=float((codes[::-1]*margin).mean()), population_optimum=.98,
         estimate=float(r.to_frame().psi.iloc[0]))
    check("assignment_bounds", r.n == N and tuple(map(float, arms)) == (0., 1., 2.)
          and codes.shape == (N,) and np.isin(codes, [0, 1, 2]).all()
          and (conditional <= oracle).all() and not (oracle+1 <= oracle).all()
          and set(r.to_frame().support) == {"experimental"})
    step("rule_plot", lambda: plot(lambda: plotting.forest(r)))
    step("save_load", lambda: replay(r))


def gain(s):
    q = effect(s)
    opts = dict(q_bounds=BOUNDS, **models(), **OPTS)
    # This API uses one seed for both the embedded fit and the half-samples.
    opts["random_state"] = GAIN_SEED
    # Public preview of the underlying arm fit only. The curve has its own draw guard.
    fit = s.identify(cl.ATE(reference=0))
    r = planned("gain", lambda: forward("gain_plan", fit.planned_fits, **opts),
                lambda: forward("gain", q.targeting_curve, "score", computed_from=["x"], score_kind="external",
                    grid=GRID, n_half_samples=2000, max_memory_bytes=2**30, **opts), 4)
    report(r)
    toc = np.array([row["estimate"] for row in r.rows("toc")])
    gains = np.array([row["estimate"] for row in r.rows("gain")])
    qgrid = np.asarray(GRID)
    expected = qgrid*(r.ate+toc)
    emit("ranked_gain", expected_toc=(2*(1-qgrid)).tolist(), toc=toc.tolist(),
         expected_gain=(qgrid*(.8+2*(1-qgrid))).tolist(), gain=gains.tolist(),
         expected_autoc=1., autoc=r.area()["estimate"], expected_qini=1/3,
         qini=r.area("qini")["estimate"], ate=r.ate, status=r.status)
    check("gain_identity", r.n_eval == N and tuple(r.grid) == GRID and r.n_half_samples == 2000
          and r.status == "experimental" and toc[-1] == 0. and np.isfinite(gains).all()
          and np.allclose(gains, expected, rtol=0, atol=1e-10)
          and not np.allclose(gains[::-1], expected, rtol=0, atol=1e-10))
    for view in ("toc", "gain"):
        step("plot_"+view, lambda: plot(lambda: r.plot(view=view)))


def rank(f):
    opts = dict(outcome="y", candidates=["a", "email", "sms"], covariates=COLS,
                estimator=TMLE(q_bounds=BOUNDS, **models(), **OPTS),
                adjust_for_other_candidates=False, multiplier_seed=MULTIPLIER_SEED)
    r = planned("rank", lambda: forward("rank_plan", cl.rank_exposures_plan, f, **opts),
                lambda: forward("rank", cl.rank_exposures, f, **opts, keep_fits=False), 12)
    report(r)
    t = r.to_frame()
    expected_set = ", ".join(COLS)
    check("adjustment", len(t) == 4 and t.adjustment_set.eq(expected_set).all()
          and not t.adjustment_set.eq(", ".join(COLS[:-1])).any(),
          columns=len(COLS), matches=t.adjustment_set.eq(expected_set).tolist())
    names = list(zip(t.candidate, t.parameter))
    wanted = [("a", key) for key in ARMS] + [("email", "ate"), ("sms", "ate")]
    emit("rank", expected=list(zip(wanted, [.4, .8, 0., 0.])),
         multiplier_seed=r.multiplier_seed, multiplier_draws=r.multiplier_draws,
         observed=list(zip(names, t.psi)), adjustment=str(r.adjustment_support))
    check("ranking", sorted(names) == sorted(wanted) and sorted(names[:-1]) != sorted(wanted)
          and r.adjustment_support.label == "experimental" and np.isfinite(t.psi).all()
          and t.p_value_adjusted.between(0., 1.).all())


def main():
    if N != 1_000_000 and not (STAGE == "refute" and N in (30_000, 100_000, 300_000)):
        raise ValueError("stream amendment only for 1M and the single main refutation")
    for cls in (CatBoostRegressor, CatBoostClassifier):
        cls.fit = metered(cls.fit)
    f, raw = step("ingest", data)
    if STAGE == "ate":
        original = f.copy(deep=False)
        original["y"] = raw
        raw_digest = digest(original)
        unbounded = study(original).identify(cl.ATE(reference=0))
        step("unbounded_plan", lambda: forward("unbounded_plan", unbounded.planned_fits,
                                               **models(), **OPTS),
             refusal="q_bounds")
        step("unbounded", lambda: forward("unbounded", unbounded.estimate, **models(), **OPTS),
             refusal="q_bounds")
        check("unbounded_unchanged", raw_digest == digest(original))
        del unbounded, original
    del raw
    before = digest(f)
    emit("input", digest=before, stage=STAGE)
    altered = f.copy(deep=False)
    altered["y"] = -f.y
    check("mutation_control", before != digest(altered))
    del altered
    try:
        if STAGE == "rank":
            rank(f)
        else:
            s = step("design", lambda: study(f))
            if STAGE in ("ate", "refute"):
                point(s)
            elif STAGE == "ep":
                ep(s, f)
            elif STAGE == "rule":
                rule(s, f)
            elif STAGE == "gain":
                gain(s)
            else:
                raise ValueError(STAGE)
    finally:
        check("input_unchanged", before == digest(f))
    emit("completed", failures=FAILURES, fits=FITS)
    return 3 if FAILURES else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except cl.CleverlyError as exc:
        emit("stopped", status="library_refusal", error=type(exc).__name__, detail=str(exc)[:2000])
        sys.exit(2)
