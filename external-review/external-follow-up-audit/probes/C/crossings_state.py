"""C: compare fixed public fits by unit, including caller process state."""
import json
import random
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_info, threadpool_limits

from cleverly import ATE, CausalStudy, PointTreatment, SplitPlan
from cleverly.exceptions import CleverlyError
from cleverly.learners import random_partition
from cleverly.plotting import forest

SEED, DRAW = 47504, 527
errors = []
count = 0


def emit(case, **values):
    try:
        line = json.dumps(dict(case=case, **values), allow_nan=False)
    except ValueError:
        errors.append(case)
        line = json.dumps(json.loads(json.dumps(dict(case=case, **values)),
                                     parse_constant=str), allow_nan=False)
    print(line, flush=True)


def state():
    name, keys, pos, gaussian, cached = np.random.get_state()
    pools = {p["filepath"]: (p["user_api"], p["prefix"], p["num_threads"])
             for p in threadpool_info()}
    return dict(numpy=(name, keys.tobytes(), pos, gaussian, cached), python=random.getstate(),
                filters=tuple(warnings.filters), showwarning=warnings.showwarning,
                rc={k: repr(v) for k, v in plt.rcParams.items()},
                figures=tuple(plt.get_fignums()), pools=pools)


def delta(before, after):
    bp, ap = before["pools"], after["pools"]
    return dict(changes=[k for k in before if before[k] != after[k]],
                rc_keys=[k for k in before["rc"] if before["rc"][k] != after["rc"].get(k)],
                figures=[before["figures"], after["figures"]],
                pool_changes=[[bp[k], ap[k]] for k in sorted(bp.keys() & ap.keys())
                              if bp[k] != ap[k]],
                pool_added=[ap[k] for k in sorted(ap.keys() - bp.keys())],
                pool_removed=[bp[k] for k in sorted(bp.keys() - ap.keys())])


def observe(case, operation, expect="accept, preserve caller state", refusal=None):
    global count
    count += 1
    out = dict(expect=expect)
    value = None
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        before = state()
        try:
            value = operation(out)
            out["outcome"] = "accepted"
            if refusal:
                errors.append(case)
        except Exception as exc:
            out.update(outcome="exception", kind=type(exc).__name__,
                       cleverly=isinstance(exc, CleverlyError), message=str(exc)[:750])
            if not (refusal and isinstance(exc, refusal)):
                errors.append(case)
        after = state()
        out.update(**delta(before, after))
        out["warnings"] = [[z.category.__name__, str(z.message)[:450]] for z in seen]
    emit(case, **out)
    for number in set(after["figures"]) - set(before["figures"]):
        plt.close(number)
    return value


def inputs():
    n = 1200
    rng = np.random.default_rng(SEED)
    x, w = rng.normal(size=(2, n))
    a = rng.binomial(1, 1 / (1 + np.exp(.25*w - .45*x)))
    y = rng.binomial(1, 1 / (1 + np.exp(.5 - .85*a - .5*x - .4*w)))
    frame = pd.DataFrame(dict(pid=np.arange(n), clinic=np.arange(n)//15,
        therapy=a, recovered=y, age_z=x, risk_z=w, mass=.8 + .25*abs(x)))
    return frame, frame.iloc[rng.permutation(n)].reset_index(drop=True)


def model():
    return LogisticRegression(max_iter=1000, tol=1e-10, random_state=SEED)


def fit(case, frame, anchor=None, *, jobs=1, keep=False, draw=DRAW, bound=None,
        adjustment=("age_z", "risk_z"),
        expect="same keyed folds, fit and inference, unchanged caller state", refusal=None):
    snapshot = frame.copy(deep=True)

    def run(out):
        out.update(jobs=jobs, keep=keep, draw=draw, bound=bound is not None, adjustment=adjustment)
        try:
            study = CausalStudy(frame, design=PointTreatment(
                treatment="therapy", outcome="recovered", adjustment=adjustment,
                weights="mass", cluster="clinic"))
            split = random_partition(len(frame), 4, seed=draw, cluster=frame.clinic.to_numpy())
            plan = SplitPlan.from_folds([split]) if bound is None else bound
            ids = np.argsort(snapshot.pid.to_numpy())
            requested = plan.to_folds()[0].assignment
            out["generator_mismatch"] = int(np.count_nonzero(requested != split.assignment))
            out["stage"] = "estimate"
            result = study.identify(ATE()).estimate(
                outcome_learner=model(), treatment_learner=model(), split_plan=plan,
                cross_fit=True, n_folds=4, n_jobs=jobs, threads_per_fit=1, keep_learners=keep,
                random_state=SEED)
            out["stage"] = "inspect"
            realized = result.split_plan.to_folds()[0].assignment
            folds = realized[ids]
            out.update(kept=result.fitted_learners is not None,
                       ignored_rows=int(np.count_nonzero(realized != requested)),
                       split_clinics=int(np.sum(np.ptp(folds.reshape(-1, 15), axis=1) != 0)),
                       sizes=np.bincount(folds).tolist())
            out["estimates"] = {}
            if anchor is not None:
                out["changed_keyed_folds"] = int(np.count_nonzero(folds != anchor[1]))
            for key, e in result.estimates.items():
                record = dict(psi=float(e.psi), plugin_se=float(e.plugin_std_error),
                              inference=e.inference, support=e.support.label)
                if e.supplies_inference:
                    record.update(se=float(e.std_error), pvalue=float(e.pvalue),
                                  ci=list(map(float, e.ci)))
                out["estimates"][key] = record
                if anchor is None:
                    continue
                ref = anchor[0].estimates[key]
                record.update(delta_psi=float(e.psi-ref.psi),
                              delta_plugin_se=float(e.plugin_std_error-ref.plugin_std_error),
                              keyed_max=float(np.max(np.abs(
                                  e.influence_curve[ids] - ref.influence_curve))),
                              positional_max=float(np.max(np.abs(
                                  e.influence_curve - ref.influence_curve))),
                              same_labels=(e.inference, e.support.label) ==
                                          (ref.inference, ref.support.label))
                if e.supplies_inference and ref.supplies_inference:
                    record.update(delta_se=float(e.std_error-ref.std_error),
                                  delta_p=float(e.pvalue-ref.pvalue),
                                  delta_ci=(np.asarray(e.ci)-ref.ci).tolist())
            return result, folds
        finally:
            try:
                pd.testing.assert_frame_equal(frame, snapshot, check_exact=True)
                out["unchanged"] = True
            except AssertionError:
                out["unchanged"] = False
                errors.append(case)

    return observe(case, run, expect, refusal)


def sensitive(out):
    before = state()
    np_seed, py_seed = np.random.get_state(), random.getstate()
    try:
        with warnings.catch_warnings(), matplotlib.rc_context(), threadpool_limits(limits=2):
            np.random.random()
            random.random()
            warnings.filterwarnings("ignore", message="C audit filter sentinel")
            plt.rcParams["lines.linewidth"] += 1
            figure = plt.figure()
            out["during"] = delta(before, state())
            plt.close(figure)
    finally:
        np.random.set_state(np_seed)
        random.setstate(py_seed)


def check_reporting(result):
    observe("summary", lambda out: out.update(length=len(str(result.summary()))))

    def plot(out):
        fig = forest(result)
        try:
            out.update(allocated=plt.get_fignums(), axes=len(fig.axes))
            fig.canvas.draw()
        finally:
            plt.close(fig)

    observe("forest", plot, "one caller-owned figure, no leak after close")
    observe("forest-wrong-label-count", lambda out: forest(result, labels=["A", "B"]),
            "ValueError before drawing, no caller state changes", ValueError)
    observe("forest-wrong-axis-count", lambda out: forest(result, xlabel=["X"]*17),
            "invalid per-panel overrides, inspect figure cleanup after refusal", ValueError)


def check_fits():
    frame, shuffled = inputs()
    anchor = fit("anchor", frame, expect="accept four whole-clinic folds, no kept learners")
    if anchor is None:
        emit("blocked", reason="anchor failed, no fit or plot comparisons")
        return
    fit("repeat", frame, anchor)
    fit("repeat-bound", frame, anchor, bound=anchor[0].split_plan)
    fit("columns", frame.iloc[:, ::-1], anchor)
    fit("adjustment", frame, anchor, adjustment=("risk_z", "age_z"))
    fit("rows", shuffled, anchor)
    fit("workers", frame, anchor, jobs=2)
    fit("keep", frame, anchor, keep=True)
    fit("rows-workers-keep", shuffled, anchor, jobs=2, keep=True)
    fit("redraw", frame, anchor, draw=DRAW+1, expect="different folds and influence values")
    fit("flip", frame.assign(recovered=1-frame.recovered), anchor,
        expect="same keyed folds, reversed ATE and changed influence values")
    within = frame.iloc[np.arange(len(frame)).reshape(-1, 15)[:, ::-1].ravel()].reset_index(drop=True)
    fit("stale-bound", within, anchor, bound=anchor[0].split_plan,
        expect="same grouped draw, changed row binding, refuse", refusal=CleverlyError)
    with threadpool_limits(limits=2, user_api="blas"):
        emit("caller-limits", pools=list(state()["pools"].values()))
        fit("restore-caller-limits", frame, anchor)
    check_reporting(anchor[0])


if __name__ == "__main__":
    random.seed(SEED)
    np.random.seed(SEED)
    sentinel = plt.figure()
    emit("revision", plans=sys.argv[1], seed=SEED, draw=DRAW, sentinel=sentinel.number,
         pools=list(state()["pools"].values()))
    try:
        observe("no-op", lambda out: None)
        check_fits()
    finally:
        observe("detector", sensitive, "only during the control, change both RNGs, filters, rc, figures and pools")
        emit("end", observations=count, inspect=errors, sentinel=plt.fignum_exists(sentinel.number),
             pools=list(state()["pools"].values()))
        plt.close(sentinel)
