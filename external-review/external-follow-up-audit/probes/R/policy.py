"""Fixed historical witnesses. Source pins, scope and results checklist in R-policy.md."""
import hashlib
from pathlib import Path
import sys
from types import ModuleType
import warnings

import numpy as np


BLOBS = {
    "stratified_law": "223839954723c6844e79b49d23b586963fd96ddc",
    "stratified_alternating_law": "45dfc08cda71c828d61fbe0cc6615c1060c324ca",
    "p10_labels": "d3568347900dc42e464baf23995ef51411bbed4b",
    "common": "a014e0ab861e63743b5021ffe91c0ed4ae4acec9",
    "p15_floor": "e2f476fe0a9c38cbe8597c2d2b99757fbb23f17a",
    "_law": "b06dba3372b5e6ee89f4b7aed75ad54d911dcb0b",
    "p04_ep_labels": "c76cee30f3c4c25f4647e94240052918dea29c7f",
    "p13_schedule_label": "da1021c7e8ad5d8fceb19d7554a7289122220d8a",
    "p14_duplicate_terms": "74e8a5f278de637583b8221e5522a2c19615506f",
    "data": "004dd2ce8158eb89e95024d7553e4c9f62f179c1",
    "learners": "181d06b7af1f27d0e1655ef7ea2d40f71a145a49",
    "fuzzer": "c463e528af9ee7d77e4ae90a33ba6cdd989f5cf0",
    "base": "f0d49b24350346e1a8cbaf1e6288575c6f1523bc",
    "p11_frozen": "d814e124f092d71126bb0889ca9d2ca2720746ae",
    "p02_labels": "09dc264db3f3bb8bbd44fb551d0383d9a223bf29",
    "p08_positivity": "dd43d9dc1b65a289f19d7faa158c0c6e9713bbf5",
}


def source(stem, *ranges):
    raw = (directory / (stem + ".py")).read_bytes()
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw, usedforsecurity=False).hexdigest()
    if blob != BLOBS[stem]:
        raise ValueError(f"unrecognized {stem} blob {blob}")
    lines = raw.decode("utf-8").splitlines(keepends=True)
    print("source", stem, blob, ranges or "all")
    if not ranges:
        return "".join(lines)
    selected = set()
    for start, end in ranges:
        if not 1 <= start <= end <= len(lines):
            raise ValueError((start, end))
        selected.update(range(start, end + 1))
    return "".join(line if i in selected else "\n" for i, line in enumerate(lines, 1))


def replay(name, code, env=None):
    if env is None:
        env = {"__name__": "__main__"}
    exec(compile(code, f"archive/{name}.py", "exec"), env)
    return env


def helper(name, code, **bindings):
    module = ModuleType(name)
    sys.modules[name] = module
    vars(module).update(bindings)
    replay(name, code, vars(module))
    return module


def observe(tag, expected, call):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            result = call()
        except Exception as exc:
            result = f"{type(exc).__name__}: {str(exc)[:360]}"
    print(tag, "| expected", expected, "| observed", result,
          "| warnings", sorted({w.category.__name__ for w in caught}))


def dosemsm():
    # Import the historical L2 draw only. The study runner and truth functions never run.
    base = helper("stratified_law", source("stratified_law", (65, 68)), np=np)
    law = helper("l2", source("stratified_alternating_law", (291, 291), (312, 335)),
                 np=np, Any=object, base=base)
    print("X158-F1 expect both links to cite T16.dose_* for in-sample stratified fits, "
          "other settings experimental or explicit refusal. Check stated calibration limits.")
    code = source("p10_labels", (1, 3), (7, 23))
    # Add the support metadata of each coefficient to the historical display.
    code = code.replace("labs = {k:", "print('rows', [(k, r[k].support.row) for k in r], "
                        "'limits', r[next(iter(r))].support.limits); labs = {k:")
    replay("p10_labels", code, {"l2_sample": law.l2_sample, "GRID": law.GRID})


def floor():
    helper("common", source("common"))
    print("X158-F7 expect unchanged psi, all experimental below floor 60 and for low support. "
          "X158-F8 expect experimental pairs and band for both nondefault kernels, "
          "supported interior default control.")
    env = replay("p15_floor", source("p15_floor", (1, 58), (64, 64)))
    for kernel, value in [("epanechnikov", np.nextafter(60., 0.)), ("uniform", 200.)]:
        def check():
            curve = env["DoseResponse"](doses=env["DOSES"], bandwidths=env["BW"],
                                        support=env["SUP"], kernel=kernel, support_floor=value)
            r = env["fit"](curve)
            return ([(s.name, s.below_floor, r[s.name].support.label) for s in r.pair_support],
                    r.band.support.label, r.band.support.reason[:300])
        observe(f"{kernel} floor={float(value)!r}", "experimental pairs and band", check)


def ep():
    helper("_law", source("_law"))
    print("X159-F1 historical 'never measured' comments predate ep-outcome-types. "
          "Expect first five supported, continuous log ratio experimental.")
    code = source("p04_ep_labels", (1, 10), (12, 39))
    code = code.replace("return r.status", "print('reason', r.status_reason); return r.status")
    env = replay("p04_ep_labels", code)
    # Divide both the outcome and its upper bound by 16, keeping the learner and log ratio.
    observe("fractional outcome log ratio", "experimental", lambda: env["run"](
        env["fpos"].assign(Y=env["fpos"].Y / 16.), False,
        env["ConditionalContrast"](env["mods"], scale="log_ratio"),
        sieve=env["sched"], q_bounds=(0., 1.)))


def schedule():
    from textwrap import dedent
    from cleverly.estimators.ep import measured_schedule
    helper("_law", source("_law"))
    print("X159-F3 expect only the ep-cate schedule supported. Integer and constant "
          "five should agree and zero should give a constant curve.")
    env = replay("p13_schedule_label", source("p13_schedule_label", (1, 11), (13, 30)))
    for n in (1500, 2000):
        print("expect experimental when wrong only at", n)
        env["label"] = f"schedule zeroed at {n}"
        env["size"] = lambda rows: 0 if rows == n else measured_schedule(rows)
        replay("p13_schedule_label", dedent(source("p13_schedule_label", (25, 29))), env)
        print(env["fit"].status_reason)


def collision():
    print("X159-F4 expect duplicate a:b refusal. Renaming the single raw column to a.b "
          "should retain seven terms, including the planted effect on a.b.")
    code = source("p14_duplicate_terms")
    replay("p14_duplicate_terms", code)
    print("control, distinct names")
    replay("p14_duplicate_terms", code.replace("a:b", "a.b"))
    print("binary outcome variant, expect duplicate a:b refusal")
    replay("p14_duplicate_terms", code.replace("M=Modifiers", 'f["Y"]=(f["Y"] > 0).astype(int)\nM=Modifiers')
           .replace("outcome_learner=LinearRegression()", "outcome_learner=LogisticRegression()")
           .replace("q_bounds=(-10,10), ", ""))


def withheld():
    from cleverly import CausalStudy, ConditionalContrast, PointTreatment
    from cleverly.bases import Linear, Modifiers
    from sklearn.linear_model import LogisticRegression

    # Short-circuit the data generator once the fixed frame and design are available.
    code = source("data", (1, 163), (265, 383), (445, 451))
    code = code.replace("def _draw_y(", "    return frame, design\n\n\ndef _draw_y(")
    data = helper("data", code)
    helper("harness", "", learners=helper("harness.learners", source("learners")))
    fuzz = helper("fuzzer", source("fuzzer", (49, 236), (312, 339)))
    case = next(c for c in fuzz.CASES if c.name == "point-bin-bin")
    frame, design = data.point(n=600, seed=0, **case.data)
    effect = CausalStudy(frame, design=PointTreatment(**design)).identify(fuzz._estimand("cate"))
    print("X159-F6 expect two reduced_regression_plugin estimates, frame and summary "
          "without a split spread. Standard TMLE should report SEs.")
    for mode, repeats in [("drtmle", 2), ("drtmle", None), ("drtmle", 3), ("tmle", 2)]:
        learners = fuzz._learners(case, frame)
        method = fuzz._method(mode, learners)
        opts = {} if repeats is None else {"repeats": repeats}
        report(effect, method, learners, opts, f"fuzzer x002 {mode} repeats={repeats}")

    # The text of the finding says x1. Use X159's own x1 law as a separate reconstruction.
    law = helper("_law", source("_law"))
    f, _ = law.make(600, seed=0, binary=True)
    design = PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3"))
    contrast = ConditionalContrast(Modifiers(["x1"]), model=Linear(["x1"]))
    report(CausalStudy(f, design=design).identify(contrast), fuzz._method("drtmle", {}),
           dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression()),
           fuzz.OPTIONS["repeated_splits"], "prose x1 drtmle repeats=2")


def report(effect, method, learners, opts, tag):
    try:
        result = effect.estimate(method, **learners, **opts, random_state=0)
    except Exception as exc:
        print(tag, "fit failed", type(exc).__name__, str(exc)[:300])
        return
    print(tag, [(k, e.inference) for k, e in result.estimates.items()])
    observe(tag, "frame with two coefficients", lambda: result.to_frame().to_string()[:1600])
    observe(tag, "summary", lambda: str(result.summary())[:1200])
    if opts:
        observe(tag, "empty for withheld, populated for TMLE",
                lambda: result.se_without_displacement)


def frozen():
    from dataclasses import replace
    helper("base", source("base"))
    print("X161-F5 expect identical psi on the same frame for both fold_rules settings, "
          "DataError before learner fits on any reordering.")
    env = replay("p11_frozen", source("p11_frozen", (1, 11)))
    original = env["fit"]
    reference = env["e"].psi
    frame = env["df"]

    def track(data, rule):
        calls = []
        def count(current, event, arg):
            if (event == "call" and current.f_code.co_name == "fit"
                    and isinstance(current.f_locals.get("self"), env["LogisticRegression"])):
                calls.append(1)
        previous = sys.getprofile()
        sys.setprofile(count)
        try:
            result = original(data, rule)
        finally:
            sys.setprofile(previous)
            print("observed logistic fit calls", len(calls))
        e = result[next(iter(result.keys()))]
        print("psi", e.psi, "difference", e.psi - reference)
        return result

    env["fit"] = track
    replay("p11_frozen", source("p11_frozen", (12, 17)), env)
    changed = frame.copy()
    changed.iloc[0, changed.columns.get_loc("W1")] += 0.25
    observe("changed covariate", "DataError", lambda: list(track(changed, env["fz"]).keys()))
    unbound = replace(env["fz"], source_fingerprint=None)
    observe("mutation, unbound rule on reversed data", "successful fit and nonzero psi difference",
            lambda: list(track(frame.iloc[::-1], unbound).keys()))


def derived():
    from textwrap import dedent
    from cleverly.inference.results import ratio_contrast, smooth_contrast

    print("X162-F1 expect experimental for all original derived estimates, "
          "same psi and CI for the two natural risk ratios.")
    env = replay("p02_labels", source("p02_labels", (1, 53)))
    replay("p02_labels", dedent(source("p02_labels", (55, 79))), env)

    inter, nat, inc = env["inter"], env["nat"], env["inc"]
    for result in (inter, nat, inc):
        print("inputs", [(k, e.support.label, e.support.row) for k, e in result.items()])
    blocks = ("ey_med[a=1,m=1]", "ey_med[a=0,m=0]")
    tilted = ("ey_med_ipsi[odds x2]", "ey_med_ipsi[natural]")

    def detail(e):
        return (e.psi, e.ci, e.support.label, e.support.row, e.support.reason[:280])

    def compare(original, other):
        return (detail(original), detail(other), "same psi and CI",
                bool(np.isclose(original.psi, other.psi) and np.allclose(original.ci, other.ci)))

    # Keep the same estimates, alpha and n and change only the composition entry point.
    for tag, fit, names, kind, direct in [
        ("natural", nat, blocks, "rr", env["via_ratio"]),
        ("incremental", inc, tilted, "rr", env["ir"]),
        ("interventional odds", inter, blocks, "or", env["o"]),
        ("interventional risk control", inter, blocks, "rr", inter.ratio(*blocks)),
    ]:
        expected = "supported" if tag.endswith("control") else "experimental"
        observe(tag, f"identical values and both {expected}", lambda: compare(direct, ratio_contrast(
            fit.estimates, *names, kind=kind, name=tag, n=fit.n, alpha=fit.alpha)))
    for tag, names, fn, direct in [
        ("proportion mediated", ["iie", "ite"], lambda x: x[0] / x[1], env["pm"]),
        ("ide squared", ["ide"], lambda x: x[0] ** 2, env["sq"]),
    ]:
        observe(tag, "identical values and both experimental", lambda: compare(
            direct, smooth_contrast(inter.estimates, fn, names, n=inter.n, alpha=inter.alpha)))
    observe("reversed natural ratio", "experimental", lambda: detail(nat.ratio(*blocks[::-1])))


def positivity():
    from cleverly import IncrementalMediation
    from cleverly.interventions import Incremental
    code = source("p08_positivity")
    # Preserve the original point comparison. Change only the slope for the overlap control.
    for slope in (4, 0.4):
        print("X162-F9 slope", slope, "expect", "both warn" if slope == 4 else "quiet control")
        env = replay("p08_positivity", code.replace("-1 + 4 * w1", f"-1 + {slope} * w1"))
        print("recorded", env["r"].fit_warnings)
        print("mediation positivity messages", [str(w.message) for w in env["seen"]
                                                if w.category.__name__ == "PositivityWarning"])
        print("summary", str(env["r"].summary())[:1400])
        # Incremental targeting truncates h and r, not g. Check the actual shares independently.
        env["InterventionalMediation"] = lambda: IncrementalMediation([Incremental(2.)])
        replay("p08_incremental", source("p08_positivity", (22, 22), (27, 38)), env)
        result = env["r"]
        view = result.nuisance.oof
        bound = 5. / (np.sqrt(len(env["f"])) * np.log(len(env["f"])))
        print("incremental expect warning if h or r share > 5%, bound", bound,
              "h", np.mean(np.any(view.h < bound, axis=1)),
              "r", np.mean(np.any(np.minimum(view.r, 1. - view.r) < bound, axis=1)),
              "recorded", result.fit_warnings)


if __name__ == "__main__":
    _, task, archive, revision = sys.argv
    directory = Path(archive)
    print("plans", revision, "task", task)
    np.random.seed(158)
    tasks = (dosemsm, floor, ep, schedule, collision, withheld, frozen, derived, positivity)
    {func.__name__: func for func in tasks}[task]()
    print("finished", task)
