"""Fixed-input variants of X151 F2, F11 and F12. Original sources are read-only."""
from math import isfinite
from pathlib import Path
import warnings
import sys

def run(name, code):
    print("probe", name, flush=True)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        state = {"__name__":"__main__"}
        try:
            exec(compile(code, name, "exec"),state)
        except Exception as exc:
            print("exception", type(exc).__name__,str(exc)[:500])
        print("warnings", sorted({(w.category.__name__,str(w.message)[:160]) for w in seen}))
    return state

def variant(src):
    assert src.count('warnings.simplefilter("ignore")')==1
    return src.replace('warnings.simplefilter("ignore")','warnings.simplefilter("always")')

def replicate_checks(src):
    from cleverly import ATE, CapabilityError, CausalStudy, PointTreatment, ReplicateDesign
    from sklearn.linear_model import LinearRegression, LogisticRegression

    setup, sep, _ = variant(src).partition("\ndef fit(cols, **kw):")
    assert sep and "32 / 31" in setup and "1:17" in setup
    for psus in (32, 16):
        data = setup
        if psus == 16:
            data = data.replace("32 / 31", "16 / 15").replace("1:17", "1:9").replace("32", "16")
        state = run(f"F2 setup PSUs={psus}", data)
        f, brr, jk1 = state["f"], state["brr"], state["jk1"]
        assert f.psu.nunique() == len(brr) == len(jk1) == psus
        bounds = (float(f.Y.min()) - 1, float(f.Y.max()) + 1)
        # Each mismatch has its own signature in data/replicates.py. A generic
        # invalid declaration (in particular the outcome scale) cannot satisfy it.
        cases = [
            ("BRR", brr, dict(type="BRR", strata="st"), None),
            ("JK1", jk1, dict(type="JK1"), None),
            ("BRR", brr, dict(type="JK1"), "type='JK1' deletes one PSU group"),
            ("JK1", jk1, dict(type="BRR", strata="st"), "type='BRR' builds each replicate from half-samples"),
            ("JK1", jk1, dict(type="BRR"), "type='BRR' builds each replicate from half-samples"),
            ("BRR", brr, dict(type="JKn", strata="st"), "type='JKn' derives each replicate's rscale"),
            ("JK1", jk1, dict(type="Fay", rho=0.5, strata="st"), "Fay replicate weights of column"),
        ]
        for cf in (False, True):
            if psus == 32 and not cf:
                continue  # The original's seven individually caught in-sample calls.
            scale = dict(q_bounds=bounds) if cf else {}
            for built, cols, declaration, signature in cases:
                with warnings.catch_warnings(record=True) as seen:
                    warnings.simplefilter("always")
                    try:
                        study = CausalStudy(f, design=PointTreatment(
                            outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"),
                            weights="w", cluster="psu",
                            replicates=ReplicateDesign(columns=tuple(cols), **declaration)))
                        fit = study.estimate(
                            ATE(), outcome_learner=LinearRegression(),
                            treatment_learner=LogisticRegression(max_iter=1000),
                            cross_fit=cf, random_state=0, outcome_by_arm=True, **scale)
                        e = fit["ate"]
                        se = e.std_error
                        observed = (e.psi, se, e.reference_df, e.support.label, e.support.row,
                                    e.support.reason)
                        matched = signature is None and se is not None and isfinite(se) and se > 0
                    except Exception as exc:
                        code = exc.refusal.reason.value if isinstance(exc, CapabilityError) else None
                        observed = (type(exc).__name__, code, str(exc))
                        matched = (signature is not None and code == "invalid_declaration"
                                   and signature in exc.refusal.condition)
                    print(f"F2 PSUs={psus} cf={cf}", scale, built, "as", declaration,
                          "expect", signature or "finite positive SE", "observed", observed,
                          "matched", bool(matched), "warnings", warning_list(seen), flush=True)


def warning_list(seen):
    return sorted({(w.category.__name__, str(w.message)) for w in seen})


def weight_checks(src):
    # Preserve tpw's design and estimator, retaining the result before the
    # four-field reduction so the actual support key can be read.
    setup, sep, _ = variant(src).partition('    return r["ate"].psi,')
    assert sep and setup.count("cross_fit=False") == 1
    for cf in (False, True):
        code = setup.replace("cross_fit=False", f"cross_fit={cf}") + "    return r\n"
        state = run(f"F12 setup cf={cf}", code)
        f, fit = state["f"], state["fit"]
        for label, frame, kwargs in [
            ("plain", f, {}),
            ("constant", f.assign(w=2.), dict(weights="w")),
            ("integer", f, dict(weights="w")),
            ("rescaled", f.assign(w=7.3*f.w), dict(weights="w")),
        ]:
            values = frame.loc[frame.C == 1, "w"] if kwargs else None
            span = (float(values.min()), float(values.max())) if kwargs else (1., 1.)
            varying = label in ("integer", "rescaled")
            assert (span[0] != span[1]) == varying
            with warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                try:
                    result = fit(frame, **kwargs)
                    e = result["ate"]
                    key = result.config.support_key
                    options = dict(key.options) if key is not None else {}
                    observed = (e.psi, e.std_error, e.support.label, e.support.row,
                                e.support.reason, options)
                    matched = (key is not None and key.weighting == "two_phase"
                               and options.get("sampling") == "declared" and (
                                   (options.get("user_weights") == "non_constant"
                                    and e.support.label == "experimental") if varying
                                   else "user_weights" not in options))
                except Exception as exc:
                    observed = (type(exc).__name__, str(exc))
                    matched = False
                print(f"F12 cf={cf} {label}", "phase-two weight range", span, "expect",
                      "user_weights=non_constant, experimental" if varying else "no user_weights option",
                      "observed", observed, "matched", matched, "warnings", warning_list(seen),
                      flush=True)


key, path = sys.argv[1:]
src=Path(path).read_text(encoding="utf-8")
run(key+" original",src)
if key=="f2":
    replicate_checks(src)
elif key=="f11":
    assert "32/31" in src and "range(32)" in src
    # Preserve the earlier 16-PSU retention result. Use a different fold assignment here.
    run("F11 split",variant(src).replace("random_state=0","random_state=95304"))
elif key=="f12":
    weight_checks(src)
else:
    raise ValueError(key)
