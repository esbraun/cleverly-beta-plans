"""Historical X163–X172 fixed-input checks. Run via long.sh at the audit pin."""
from collections import Counter
from contextlib import ExitStack
from dataclasses import replace
import functools
import hashlib
from pathlib import Path
import sys
from textwrap import dedent
from types import ModuleType
from unittest.mock import patch
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression


BLOBS = {
    "X163-F1.md": "214ebe3ea15ab2763161278f266522d7075ce01d",
    "X163-F7.md": "abbaa3080b056618090cde5d19299903e753c25a",
    "X163-F8.md": "7c84b968bf643ba848dfee10f30cc4b19a89b9ce",
    "p05_edges": "c1e43ad504408bc95c217e87d47d7698a06366d1",
    "p02_panel": "1042ee01593555a9564ada705df7401164fad8be",
    "r12_categorical_ints": "ccd102098a0487e4e5404da9a262e6bcf31d819c",
    "r06_separation": "297ab3e1279f47eef80d32b99b7e3641360d9926",
    "r07_point_separation": "80c1182a04600922b0024b7aa274fcc83ccd7182",
    "test_longitudinal_classifier_outcome": "1e975cc44fcab8e61d31bb1e72cf4f6115bdec74",
    "discrete_law_longitudinal_horizon": "bfba69c5c9d46b4ad6049e87b0d41046ea2e6740",
    "longitudinal_horizon_plans": "1139df6ad90b5f7e8395de9777d7ef5dd4cea350",
    "p01_fast_bootstrap": "b1cfda3b3e9a90f9ddba891d08309fa31f6aea5b",
    "q01_fast_path_options": "7aa983dca6592f28d17bfe1739c5809abc3c3826",
    "q02_step_bound_identity": "bf5d82424e3ace007a3557c6621b1e804b2a3f8c",
    "q04_step_bound_bca": "18ac9d52d4dde8171e44a18825313faf4f572121",
    "p04_blip_basics": "bd35a0a57c7ff4abe1cbbe4ba6df1795d1ae680b",
    "p03_sep": "646f8d6a61b7eadb8810569b7081f45439bdf54a",
    "p04_point_sep": "91b7099432c5a45708b867105bf13e2c12600f2c",
    "p10_views": "82ea876846c70834a9e158e1316bfb81f5f30cdc",
    "p18_backends": "11844e36203f6819045c191712f9944f946427c7",
    "p02_edges": "ec49ceae6f2525e2f49a87060bb2fff0a8d5acdf",
    "law": "0398a9b168597d5e136edc9820a43df3fec75e20",
    "f1_nco_classifier": "e78acb815b5f260030a1bda41ae7bd91c24fb7b6",
    "f2_case_control_placebo": "de2391a91f4df0a17434ef1dea1f41229a07d499",
    "p15_checkpoint_series_key": "83b84cd2d5ec7cb89feea7dc1300bb991e15cf05",
}


def source(stem, *ranges):
    raw = (archive / (stem if stem.endswith(".md") else stem + ".py")).read_bytes()
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw, usedforsecurity=False).hexdigest()
    if blob != BLOBS[stem]:
        raise ValueError((stem, blob))
    print("source", stem, blob, ranges or "all")
    lines = raw.decode().splitlines(keepends=True)
    if not all(1 <= a <= b <= len(lines) for a, b in ranges):
        raise ValueError(ranges)
    return "".join(line if not ranges or any(a <= i <= b for a, b in ranges) else "\n"
                   for i, line in enumerate(lines, 1))


def replay(code, **bindings):
    env = dict(__name__="__main__", **bindings)
    with warnings.catch_warnings():
        exec(compile(code, f"archive/{task}", "exec"), env)
    return env


def module(stem, *ranges):
    mod = sys.modules[stem] = ModuleType(stem)
    exec(compile(source(stem, *ranges), f"archive/{stem}.py", "exec"), vars(mod))
    return mod


def observe(label, expected, call):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            value = call()
        except Exception as exc:
            value = f"{type(exc).__name__}: {str(exc)[:450]}"
    print(label, "| expected", expected, "| observed", value,
          "| warnings", sorted({w.category.__name__ for w in caught}))


def categories():
    print("X163-F1 expect string and categorical fits. Integer categories should match "
          "dummy columns to rounding and differ from the planted raw-code fit.")
    minimal = dedent(source("X163-F1.md", (28, 36))).replace(
        "LTMLE({", "result = LTMLE({").replace("n_folds=2,", "n_folds=2, random_state=0,")
    observe("inline 500", "fit", lambda: list(replay(minimal)["result"]))
    env = replay(source("p05_edges", (1, 27), (40, 41)))
    import pandas as pd
    import pyarrow as pa
    df = env["df"]
    for name, frame in [("string", df.assign(W2s=df.W2s.astype("string"))),
                        ("arrow", pa.Table.from_pandas(df, preserve_index=False))]:
        env["run"](name, frame, spec_over={"baseline": ["W1", "W2s"]})
    varying = df.assign(L2c=pd.cut(df.L2, [-np.inf, 0., np.inf], labels=["lo", "hi"]))
    env["run"]("time-varying category", varying, spec_over={"time_varying": [[], ["L2c"]]})
    observe("r12", "three fits", lambda: bool(replay(source("r12_categorical_ints"))))
    panel = replay(source("p02_panel", (1, 29)))
    for col in ("age", "eng"):
        def read():
            changed = panel["panel"].copy()
            changed[col] = np.where(changed[col] > 0, "hi", "lo")
            data = panel["LongitudinalData"].from_long_panel(changed, **panel["design"])
            return data.history_names(2)
        observe("panel " + col, "level names in history", read)


def views():
    print("X163-F1 survival siblings. Expect both discrete fits to read strings, "
          "the oversize category to name cat on refusal, and continuous time to name x3.")
    replay(source("p10_views", (1, 13), (37, 43)))
    # Advance the generator exactly as p18 did, omitting the wide fit.
    replay(source("p18_backends", (1, 19), (28, 30), (32, 33)))
    module("law", (1, 40))
    env = replay(source("p02_edges", (7, 16), (18, 42), (55, 55)))
    env["run"]("numeric", env["f"], **env["INS"])
    print("expect numeric control ran", env["rows"])


def diagnostic(r):
    from cleverly.validation._nuisance_summary import _weight_notes
    observe("support", "at-risk column for eligible fits",
            lambda: r.diagnostics.support().to_frame().to_string(index=False))
    observe("assess().summary()", "nonempty summary without note collision",
            lambda: len(str(r.assess().summary())))
    def notes():
        reading = r.diagnostics.nuisance_models().weight_calibration
        failures = [t for t in reading.tests if t.finding]
        actual = [n.code for n in _weight_notes(reading)]
        # Deliberately restore the former one-note-per-failure construction.
        old = [n.code for t in failures for n in _weight_notes(replace(reading, tests=(t,)))
               if n.code == "inverse_weight_finding"]
        return dict(failures=[t.name for t in failures], current=actual, old=old)
    observe("inverse weights", "one current finding code if any breach, duplicate old "
            "codes for >=2 breaches", notes)


def separate():
    print("X163-F4/F6 expect PositivityWarning for the planted separation, "
          "positive at-risk shares despite low follower weights, summaries even with repeats.")
    code = source("r06_separation", (1, 20))
    # The original truth predates overwriting A1. Do not compare it with these fits.
    code += '\n    diagnostic(r)\n'
    replay(code, diagnostic=diagnostic)
    replay(source("r07_point_separation"))
    for repeats in (1, 2):
        print("three folds, repeats", repeats)
        replay(code.replace("(1, 2):", "(3,):").replace("n_folds=nf,", f"n_folds=nf, repeats={repeats},"),
               diagnostic=diagnostic)
    print("restore A1, expect no first-node separation warning")
    replay(code.replace('df["A1"] = (df.W1 > 0).astype(float)', 'pass'), diagnostic=diagnostic)


def hazard():
    print("X168-F4 and X163-F4 expect both curves and point to warn. Compare t=1 "
          "shares to the opposite W1 fraction. Removing separation should silence that alarm.")
    code = source("p03_sep", (1, 19))
    code = code.replace("cross_fit=False", "random_state=0, cross_fit=False")
    code += '    print(r.diagnostics.support().to_frame().to_string(index=False))\n'
    code += '    print("arm1, arm0 nonfollowers", (g.W1 == 0).mean(), (g.W1 == 1).mean())\n'
    replay(code)
    replay(source("p04_point_sep"))
    print("variant: cross-fit")
    replay(code.replace("cross_fit=False", "cross_fit=True"))
    print("control: original A")
    replay(code.replace('g["A"] = g["W1"]', "pass"))


def cat():
    from catboost import CatBoostClassifier
    return CatBoostClassifier(iterations=50, random_seed=0, thread_count=1,
                              allow_writing_files=False, verbose=False)


def counted(label, expected, call):
    from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
    from catboost import CatBoostClassifier

    calls = Counter()

    def spy(method, name):
        @functools.wraps(method)
        def track(*a, **kw):
            calls[name] += 1
            return method(*a, **kw)
        return track

    with ExitStack() as stack:
        for cls in (LogisticRegression, LinearRegression, RandomForestClassifier,
                    HistGradientBoostingClassifier, CatBoostClassifier):
            stack.enter_context(patch.object(cls, "fit", spy(cls.fit, cls.__name__)))
        observe(label, expected, call)
    print("local learner fits", dict(calls))


def classes():
    from sklearn.ensemble import RandomForestClassifier
    from cleverly.longitudinal import LTMLE, SDR, SequentialGComputation, ParametricGFormula

    source("X163-F7.md")
    source("X163-F8.md")
    p = replay(source("p05_edges", (1, 12)))
    print("X163-F7 prose reconstruction on p05 panel. Expect zero fits for refusals.")
    for cls in (LTMLE, SDR, SequentialGComputation):
        for outcome in (LogisticRegression(), RandomForestClassifier(random_state=0, n_jobs=1)):
            for declare in (False, True):
                opts = dict(p["kw"], outcome_learner=outcome)
                if not declare:
                    del opts["pseudo_learner"]

                def fit():
                    r = cls({"always": 1, "never": 0}, reference="never", random_state=0,
                            n_folds=1, **opts).fit(p["frame"], **p["spec"])
                    return r[p["K"]].psi

                counted((cls.__name__, type(outcome).__name__, declare),
                        "finite fit" if declare else "MethodConfigurationError naming pseudo_learner", fit)

    print("X163-F8 count fixture from fix, genuine CatBoost, plus outcome-type control.")
    f = replay(source("test_longitudinal_classifier_outcome", (9, 15), (18, 18), (21, 33), (54, 74)))
    counts = f["counts"]()
    print("counts", counts.Y.value_counts().to_dict())
    for cls in (LTMLE, SDR, SequentialGComputation, ParametricGFormula):
        options = dict(random_state=0, n_folds=1)
        if cls is ParametricGFormula:
            options["covariate_types"] = {"L2": "normal"}
        else:
            options["pseudo_learner"] = LinearRegression()
        for learner in (LogisticRegression(max_iter=1000), cat(), LinearRegression()):
            counted((cls.__name__, type(learner).__name__),
                    "finite fit" if isinstance(learner, LinearRegression) else "CapabilityError before fits",
                    lambda: f["_fit"](cls, counts, learner, **options)[p["K"]].psi)
    binary, _ = p["make_longitudinal"](n=600, seed=2)
    counted("binary CatBoost", "finite fit", lambda: LTMLE(
        f["PLANS"], reference="never", random_state=0, n_folds=1,
        **dict(p["kw"], outcome_learner=cat())).fit(binary, **f["SPEC"])[p["K"]].psi)


def bootstrap(code, **bindings):
    law = module("discrete_law_longitudinal_horizon")
    plans = module("longitudinal_horizon_plans")
    return replay(code, law_=law, plans_=plans, **bindings)


def compare(a, b):
    left, right = a.bootstrap, b.bootstrap
    print("n_failed", left.n_failed, right.n_failed)
    for attr in ("draws", "std_errors"):
        x, y = getattr(left, attr), getattr(right, attr)
        if set(x) != set(y) or not x:
            raise ValueError("missing or unmatched " + attr)
        gaps = np.asarray([np.max(np.abs(np.asarray(x[k]) - np.asarray(y[k]))) for k in x])
        print(attr, "max difference", np.max(gaps), "keys", len(gaps),
              "lengths", sorted({len(v) for v in x.values()}))


def trim():
    print("X164-F1 expect no trimmed replicate. Default and Markov gaps <=1e-10. "
          "At B=60 expect identical percentile results and retained draws.")
    code = source("p01_fast_bootstrap", (1, 16), (18, 21), (25, 115))
    # Keep the fit with the untrimmed mechanism as a mutation at identical resamples.
    code = code.replace("if rep is None:", "saved[name, label] = (model, result, rep)\n        if rep is None:")
    env = bootstrap(code, saved={})
    compare(env["a"], env["b"])
    for name in ("SDR", "LTMLE"):
        _, free, free_rep = env["saved"][name, "control"]
        for bound in (0.9, 0.8):
            if bound == 0.9:
                model, r, rep = env["saved"][name, "ratio_trim=0.9"]
            else:
                model, r, rep = env["fit"](name, ratio_trim=bound)
            print(name, bound, "fast", rep is not None, "expected False")
            print("mutation dropping trim, expect gap >1e-6", env["gap"](model, r, free_rep))
            print("point gap", max(abs(r[k].psi - free[k].psi) for k in r))
            if rep is not None:
                print("trimmed fast gap", env["gap"](model, r, rep))


def identity():
    print("X164-F3 expect max identity gap <=1e-10. Bound must change at least one point.")
    q01 = bootstrap(source("q01_fast_path_options", (1, 15), (17, 19), (23, 57)))
    code = source("q02_step_bound_identity", (1, 14), (18, 26))
    code = code.replace("fast = rep(", "pairs.append((result, rep))\n    fast = rep(")
    code = code.replace('{"step_bound": 1e-4}):',
                        '{"step_bound": 1e-4}, {"step_bound": 1e-4, "step_search": False}):')
    pairs = replay(code, pairs=[], q01=q01)["pairs"]
    free = pairs[0][1](np.arange(q01["N"]))
    for result, _ in pairs[1:]:
        print("mutation ignoring bound, expect >0.01",
              max(abs(result[k].psi - free[k][0]) for k in free))


def bca():
    print("X164-F3 expect matching BCa intervals, bootstrap labels and gaps <=1e-10. "
          "Historical 'fast path' means ordinary dispatch, which may fall back.")
    code = source("q04_step_bound_bca", (1, 12), (14, 16), (20, 37))
    code += '\n    results.append(r)\n'
    env = bootstrap(code, results=[])
    compare(*env["results"])


def blip():
    print("X165-F2 expect finite intervals, experimental support, bands starting at 40 clusters.")
    code = source("p04_blip_basics", (1, 14), (45, 50), (70, 70))
    code = code.replace("x = fn();", "x = fn(); describe(x);")

    def describe(x):
        print("band", x.simultaneous is not None, "finite SE",
              all(np.isfinite(x[k].std_error) for k in x),
              "support", sorted({x[k].support.label for k in x}))

    env = replay(code, describe=describe)
    frame, _ = env["make_longitudinal"](n=1200, seed=3, censoring=False)
    for groups, toggle in ((39, True), (40, True), (40, False)):
        data = frame.assign(c=np.arange(len(frame)) % groups)
        env["show"](f"{groups} simultaneous={toggle}",
                    lambda: env["BP"](simultaneous=toggle).fit(data, id="c", **env["kw"]))


def control():
    from sklearn.ensemble import HistGradientBoostingClassifier

    print("X172-F1 expect a preflight refusal even when the placebo comes first.")
    code = source("f1_nco_classifier", (1, 15))
    # Use the original request for both public entry points.
    code = code.replace("fit.diagnostics.refute(", "request = dict(")
    for outcome in (LogisticRegression(), HistGradientBoostingClassifier(random_state=0), cat()):
        env = replay(code.replace("outcome_learner=LogisticRegression()", "outcome_learner=outcome"),
                     outcome=outcome)
        print("binary fit", type(outcome).__name__, env["fit"]["ate"].psi)
        diagnostics = env["fit"].diagnostics
        settings = dict(env["request"], random_state=0)
        for fn in (diagnostics.planned_refits, diagnostics.refute):
            counted(fn.__name__, "CapabilityError naming negative_control_learner, zero fits",
                    lambda: type(fn(**settings)).__name__)
        # A permitted learner should make both tests run and register real refits.
        def permitted():
            result = diagnostics.refute(**settings, negative_control_learner=LinearRegression())
            return len(result["placebo"].values), result["negative_control_outcome"].statistic
        counted("with explicit regressor", "20 placebo draws, finite statistic and positive fit counts",
                permitted)


def placebo():
    import copy
    import importlib
    refute = importlib.import_module("cleverly.validation.refute")
    original = refute._permuted_treatment
    code = source("f2_case_control_placebo")
    print("X172-F2 expect each placebo treatment to match a pooled permutation exactly. "
          "The old within-Y mutation must conserve counts by Y and disagree with pooled.")
    for fraction in ("0.6", "0.4"):
        print("control sampling fraction", fraction)
        seen = Counter()

        def checked(data, rng):
            a = np.asarray(data.treatment)
            y = np.asarray(data.outcome)
            expected = copy.deepcopy(rng).permutation(a)
            old_rng = copy.deepcopy(rng)
            old = a.copy()
            for label in np.unique(y):
                rows = y == label
                old[rows] = old_rng.permutation(a[rows])
            actual = original(data, rng)
            seen["calls"] += 1
            seen["exact_pooled"] += int(np.array_equal(actual, expected))
            seen["mutation_pooled"] += int(np.array_equal(old, expected))
            for name, treatment in (("actual", actual), ("old", old)):
                seen[name + "_kept_counts"] += int(all(
                    treatment[y == label].sum() == a[y == label].sum() for label in np.unique(y)))
            return actual

        with patch.object(refute, "_permuted_treatment", checked):
            env = replay(code.replace("frac=0.6", "frac=" + fraction))
        print("frame n", len(env["sample"]), "by outcome", env["sample"].groupby("Y").A.mean().to_dict(),
              "draw count", len(env["placebo"].values), "permutation checks", dict(seen))


def keys():
    import polars as pl

    print("X172-F11 expect all three historical key comparisons False.")
    env = replay(source("p15_checkpoint_series_key"))
    key = env["config_key"]
    a, b = env["a"], env["b"]
    for kind, x, y in (("pandas series", a, b), ("pandas frame", env["fa"], env["fb"]),
                       ("polars series", pl.from_pandas(a), pl.from_pandas(b)),
                       ("polars frame", pl.from_pandas(env["fa"]), pl.from_pandas(env["fb"]))):
        copy = x.copy() if kind.startswith("pandas") else x.clone()
        print(kind, "expect old repr collision True, new collision False, copy equal True |",
              repr(x) == repr(y), key(x) == key(y), key(x) == key(copy))
    print("rename and index-only edit expect False False |", key(a) == key(a.rename("other")),
          key(a) == key(a.rename(index={500: 3000})))


if __name__ == "__main__":
    _, task, directory, rev = sys.argv
    archive = Path(directory)
    np.random.seed(0)
    print("begin", task, rev)
    tasks = (categories, views, separate, hazard, classes, trim, identity, bca, blip, control,
             placebo, keys)
    {fn.__name__: fn for fn in tasks}[task]()
    print("finished", task)

