"""Run a single, verified historical regression witness. See briefs/R-recovered.md."""
import hashlib
from pathlib import Path
import sys
import warnings

import numpy as np

BLOBS = {
    "slots": "38826a6885746a240e0339d54d49e0ea58c34074",
    "labels": "7c8bab62892ac95453feec9548e336c67c0cd3a0",
    "nan": "7836d9064019a916ac3ff8e8742e3bb281d62746",
    "reach": "7e089c97cea0f6d51fdf83116e9698d20f24a577",
    "levels": "0b1dd00565128626805a6d2f041e6fe58fbddbbe",
    "atoms": "6de66832458c73e52f8b0f19e5c82363cd9075be",
    "shift": "eba3cb2e3582dd80b67dbddf158a49fe6277f869",
    "_common": "b34c66bba9cac0ddc15a3b226f7dcaa094ba3aae",
    "roles": "5f1ebd0853b935fcacb56f456d64175825f897b8",
    "att": "8b888ea8fd48daa98d84e95b7912d17f9bbda8a7",
    "ids": "f154be0aa18b32b85f87c9c95a620a3c39027661",
    "bands": "f3d77abc8bdd81fc69ded5758be8503dba771d36",
    "trial": "be9b25666762deeda6fed31fd47c6991cdd91ef6",
    "point": "5ae6c4487c0d9d8f34037b4156888febfb06c011",
    "keys": "347125f6234e64639c6dee9f95e17d96058bd559",
    "regime": "6c8933ba236f06df0486bcffdef5e4ae75a3fc69",
}


def verified(name):
    raw = (directory / (name + ".py")).read_bytes()
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw, usedforsecurity=False).hexdigest()
    if blob != BLOBS[name]:
        raise ValueError(f"unrecognized {name} blob {blob}")
    print("source", name, revision, blob)
    return raw.decode("utf-8").splitlines(keepends=True)


def select(*ranges):
    """Keep 1-based inclusive ranges, preserving original indentation and line numbers."""
    selected = set()
    for start, stop in ranges:
        if not 1 <= start <= stop <= len(lines):
            raise IndexError((start, stop))
        selected.update(range(start, stop + 1))
    print("lines", ranges)
    return "".join(s if i in selected else "\n" for i, s in enumerate(lines, start=1))


def replay(source):
    exec(compile(source, f"archive/{task}.py", "exec"), env)


def observe(tag, expected, call):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            result = call()
        except Exception as exc:
            result = f"{type(exc).__name__}: {str(exc)[:400]}"
    print(tag, "| expected", expected, "| observed", result,
          "| warnings", sorted({w.category.__name__ for w in caught}))


def data():
    if task == "slots":
        print("X146-F1 expect configuration refusals for names and finite estimates by index")
        replay(select((1, 17), (20, 46), (65, 65), (72, 89), (94, 131)))
    elif task == "labels":
        print("X146-F2 expect named numeric-target refusal for strings and classes 1,2 "
              "with same column 1 probabilities as the 0,1 control")
        replay(select((1, 19), (21, 39), (49, 57), (85, 94)))
        ref = env["SuperLearner"](library=env["clf_lib"], n_folds=3, random_state=1,
                                  task="classification").fit(env["x"], env["yb"])
        prob = ref.predict_proba(env["x"])
        print("0,1 control", prob[:2].round(3).tolist(), "mean col1", prob[:, 1].mean(),
              "swapped mean", prob[:, 0].mean())
    elif task == "nan":
        print("X146-F3 expect GLM and screen NaN DataError, clean screen retains W0,W1")
        # Preserve all random draws, including y3 and the p>n screen's input.
        replay(select((1, 16), (18, 40), (63, 63), (67, 67), (70, 75), (77, 77), (80, 80)))
    elif task == "reach":
        print("X146-F2 expect only 0,1 targets and matching ATE up to flipped fold effects")
        replay(select((1, len(lines))))
    elif task == "levels":
        print("X146-F8/F9 direct check only. Read the column for class 2, not a fixed index.")
        replay(select((1, 31), (43, 46)))
        sl = env["sl"]
        idx, = np.flatnonzero(sl.classes_ == 2)
        print("expect near", np.mean(env["y"] == 2), "observed mean P(class 2)",
              sl.predict_proba(env["x"])[:, idx].mean())
    elif task == "atoms":
        print("X146-F8 expect positive high-atom correlations, masses near observed shares, "
              "last column for label 2 in both unit cases")
        replay(select((1, len(lines))))
    elif task == "shift":
        print("X146-F8 expect finite public shift fits. Inspect labels and SE alongside p13.")
        # Omit the separate million-draw truth illustration. No coverage or bias judgement.
        replay(select((1, 14), (17, 25)))


def containers():
    from types import ModuleType
    helper = ModuleType("_common")
    exec(compile("".join(verified("_common")), "archive/_common.py", "exec"), vars(helper))
    sys.modules["_common"] = helper
    if task == "roles":
        print("X147-F1 expect both mechanism sets to retain W1 and strata on S2 to work")
        replay(select((1, 10)))
    elif task == "att":
        print("X147-F2 ATT comparison, expect default and explicit to agree if listed")
        # Keep only the final tuple. RR, OR and EY are scheduled with primary_data.py.
        source = select((1, 14))
        header = lines[9].rstrip()
        if not header.endswith('(cv.ATT(), "att")]:'):
            raise ValueError(header)
        replay(source.replace(header, 'for est, sel in [(cv.ATT(), "att")]:'))
    else:
        print("X147-F3 expect string control fit and refusals for NaN, pd.NA and None")
        replay(select((1, 6), (11, 17)))


def bands():
    from cleverly.inference.multiplier import median_bands
    print("X149-F1 expect ungrouped refusal and grouped band identical to fitted band")
    replay(select((1, 22), (78, 95)))
    fitted = env["fit_band"].critical_value
    print("fit", fitted)
    # A refusal on line 96 is expected. Run 97 independently in the same namespace.
    for i, var in [(96, "direct"), (97, "with_cl")]:
        def run():
            replay(select((i, i)))
            c = env[var].critical_value
            return c, "difference", c - fitted
        observe(var, "CapabilityError" if i == 96 else fitted, run)
    fam = env["family"]
    cl = env["cl"]
    for name, ids in [("absent", None), ("coarser", cl // 2), ("valid", cl)]:
        observe("median " + name, fitted if name == "valid" else "CapabilityError",
                lambda: median_bands([fam, fam], fam, cluster=ids, random_state=0).critical_value)
    # Bypass the family guard deliberately. This is a sensitivity control only.
    score = np.column_stack([e.influence_curve for e in fam.values()])
    se = np.array([e.std_error for e in fam.values()])
    observe("row-draw mutation", f"smaller than {fitted}",
            lambda: env["multiplier_critical_value"](score, se, n=len(cl), n_replicates=10000,
                                                      kind="mammen", random_state=0))


def trial():
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    replay(select((1, 10), (13, 18)))
    frame = env["frame"]
    integer = frame.assign(Y=np.clip(np.round(frame.Y), -2, 5).astype(int))
    print("X154-F6 integer outcome", integer.Y.value_counts().sort_index().to_dict())
    logit = env["LogisticRegression"]
    linear = env["LinearRegression"]
    design = env["TrialWithExternalData"](outcome="Y", treatment="A", adjustment=("W1", "W2"),
                                         source="S")
    fit_calls = []

    def count(frame, event, arg):
        if event == "call" and frame.f_code.co_name == "fit":
            obj = frame.f_locals.get("self")
            if isinstance(obj, (logit, linear)):
                fit_calls.append(type(obj).__name__)

    for name, data, learner in [
        ("integer classifier", integer, logit()),
        ("integer pipeline", integer, make_pipeline(StandardScaler(), logit())),
        ("integer regressor", integer, linear()),
        ("continuous classifier", frame, logit()),
    ]:
        method = env["AdaptiveTMLEMethod"](
            models=env["ModelSpec"](outcome_learner=learner, treatment_learner=logit()),
            cross_fitting=env["CrossFitting"](n_folds=3, learner_folds=3))
        effect = env["CausalStudy"](data, design=design).identify(env["TrialATE"](population="trial"))
        for op in ("planned_fits", "estimate"):
            def call():
                fit_calls.clear()
                old = sys.getprofile()
                sys.setprofile(count)
                try:
                    result = getattr(effect, op)(method=method, random_state=1)
                finally:
                    sys.setprofile(old)
                if op == "planned_fits":
                    return str(result)[:180]
                return result.estimate.psi, result.estimate.std_error

            expected = "CapabilityError before any observed LR fit"
            if name == "integer regressor":
                expected = "plan, zero fits" if op == "planned_fits" else "finite psi/SE, fits > 0"
            observe(name + " " + op, expected, call)
            print("observed sklearn logistic/linear fit calls", len(fit_calls))


def riesz():
    if task == "keys":
        print("X155-F4 expect default supported, changed options experimental or refused, "
              "extreme penalties may give a zero-representer refusal")
        replay(select((1, len(lines))))
    elif task == "point":
        print("X155-F4 expect RR default supported, appendix/fixed penalty/user sieve experimental")
        replay(select((1, 16), (18, 37), (48, 49), (51, 54)))
        rep = env["DirectRiesz"]
        for key, strategy in [("fixed", rep(penalty=0.5)), ("inner2", rep(inner_folds=2))]:
            env["row"]("expect experimental RR " + key, estimand=env["RiskRatio"](),
                       representer=strategy)
    else:
        from cleverly.bases import Cosine, Sieve, Tensor
        from cleverly.riesz import DirectRiesz
        replay(select((1, 15), (17, 22)))
        # Same two-node panel for all variants. Only the representer changes.
        basis = [Cosine([c], 3, domains={c: (-8., 8.)}) for c in ("W1", "W2")]
        sieve = Sieve(Tensor(*basis), lambda n: max(3, int(n ** 0.2)))
        for key, options in [("default", {}), ("fixed", {"penalty": 0.5}),
                             ("c2", {"c2": 0.99}), ("inner2", {"inner_folds": 2}),
                             ("sieve", {"dictionary": sieve})]:
            def fit():
                res = env["contrast"].estimate("riesz_tmle", representer=DirectRiesz(**options),
                                               **env["L"])
                f = res.to_frame()
                cols = [c for c in ("estimand", "psi", "std_err", "support", "inference",
                                     "support_reason") if c in f]
                return f[cols].round(6).to_dict("records")
            observe("X155-F4 regimen " + key,
                    "supported control" if not options else "experimental or named refusal", fit)


if __name__ == "__main__":
    _, task, archive, revision = sys.argv
    directory = Path(archive)
    np.random.seed(146)
    lines = verified(task)
    env = {"__name__": "__main__"}
    if task in {"slots", "labels", "nan", "reach", "levels", "atoms", "shift"}:
        data()
    elif task in {"roles", "att", "ids"}:
        containers()
    elif task == "bands":
        bands()
    elif task == "trial":
        trial()
    elif task in {"point", "keys", "regime"}:
        riesz()
    else:
        raise ValueError(task)
