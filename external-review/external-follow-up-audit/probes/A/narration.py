"""Selective A checks only. Run from the audit directory under briefs/A-narration.md."""
import contextlib
import hashlib
import inspect
import io
import json
import os
import platform
import random
import re
import subprocess
import sys
import warnings
from importlib import metadata
from pathlib import Path
from statistics import NormalDist

import cleverly as c
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
BLOB = "a7e8f77b46a72292704857a97d87b1f5984c2e6e"
ARCHIVE = "tests/canonical/tmle3/replicates.parquet"
SEED = 72113031
kind, revision, root_arg = sys.argv[1:]
root = Path(root_arg).resolve()
pkg = Path(c.__file__).resolve().parent
random.seed(SEED)
np.random.seed(SEED)


def git(directory, *args):
    return subprocess.check_output(["git", "-C", directory, *args]).decode().strip()


def emit(case, **fields):
    print(json.dumps(dict(case=case, **fields), allow_nan=False), flush=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fresh():
    # A new fixed input. No study generator, docs fixture, stored output or prior sample.
    rng = random.Random(SEED)
    rows = []
    for i in range(1040):
        x, z = rng.randrange(-3, 4), rng.randrange(-2, 3)
        arm = int(rng.randrange(100) < 49 + 5*x - 4*z)
        y = int(rng.randrange(100) < 37 + 12*arm + 4*x + 3*z)
        event = rng.randrange(10)
        rows.append((x, z, arm, y, i % 2, 3 + event if event < 3 else 8,
                     1 + int(rng.randrange(4) == 0) if event < 3 else 0))
    return pd.DataFrame(rows, columns=["u", "v", "offer", "response", "trial", "day", "code"])


def identity(frame):
    data = frame.to_csv(index=True, lineterminator="\n").encode()
    return hashlib.sha256(data).hexdigest()


def saved_claims():
    # The only two Markdown pages retaining stdout. Never execute the stored code.
    path = Path("runs/A") / (kind + ".jsonl")
    rows = path.read_text(encoding="utf8").splitlines()
    assert json.loads(rows[1])["package"][0] == ("src" if kind == "source" else "site-packages")
    readme, quick = [json.loads(rows[i]) for i in (4, 8)]
    assert readme["page"] == "README.md" and quick["page"] == "docs/getting-started/quickstart.md"
    assert not (readme["errors"] or quick["errors"])
    main, = readme["outputs"]
    question, crude, fit_text, table, checks, benchmark, binary = quick["outputs"]
    def compact(s):
        return " ".join(s.split())
    def matches(s, text):
        return compact(text) in compact(s)
    def deferred(s):
        return matches(s, "Checks run: 8 Not run: 9") and matches(s, "learners needs an explicit checks")
    values = {
        "readme": matches(main, "ate 1.513 0.046 [1.422, 1.604] <0.0001"),
        "setting": matches(question, "q_bounds=(lower, upper) or cross_fit=False"),
        "crude": matches(crude, "means: 1.62 population ATE: 1.50"),
        "tuple": matches(fit_text, "TMLE: 1.513, 95% CI [1.422, 1.604]"),
        "table": matches(table, "ate 1.512865 1.422224 1.603532 supported"),
        "deferred": deferred(checks),
        "bounds": matches(benchmark, "ate 1.513 [1.237, 1.788] [1.160, 1.865]"),
        "binary": matches(binary, "ate 0.217 0.022 [0.173, 0.260]"),
    }
    controls = {
        "stale_count": deferred(re.sub(r"Not run:\s+9", "Not run: 8", checks)),
        "lost_role": deferred(checks.replace("learners ", "other ")),
        "old_interval": matches(main, "ate 1.513 0.046 [1.422, 1.603] <0.0001"),
        "changed_status": matches(table, "ate 1.512865 1.422224 1.603532 experimental"),
        "swapped_limits": matches(benchmark, "ate 1.513 [1.160, 1.865] [1.237, 1.788]"),
    }
    return dict(archive=digest(path), values=values, controls=controls)


def audit_study():
    # Read once from the tracked fixture. Do not import a study or regenerate samples.
    path = root / ARCHIVE
    assert git(root, "rev-parse", PIN + ":" + ARCHIVE) == git(root, "hash-object", str(path)) == BLOB
    df = pd.read_parquet(path, engine="pyarrow", filters=[
        ("implementation", "==", "cleverly"), ("scenario", "==", "continuous"),
        ("estimand", "==", "ate")])
    assert len(df) == df.replicate.nunique() == 1600 and df.n.eq(1000).all()
    assert df.inference_scale.eq("identity").all() and df.truth.nunique() == 1
    assert df.implementation.eq("cleverly").all() and df.scenario.eq("continuous").all()
    assert df.estimand.eq("ate").all() and (df.std_error > 0).all()
    assert np.isfinite(df[["estimate", "truth", "std_error", "ci_lower", "ci_upper"]]).all().all()
    saved = (df.ci_lower <= df.truth) & (df.truth <= df.ci_upper)
    z = NormalDist().inv_cdf(.975)
    normal = (df.estimate - df.truth).abs() <= z * df.std_error
    changed = df.covered.copy()
    changed.iloc[0] = 1 - int(changed.iloc[0])
    assert saved.eq(df.covered).all() and int(saved.ne(changed).sum()) == 1
    return dict(blob=BLOB, sha256=digest(path), rows=len(df), z=z,
                stored_hits=int(saved.sum()), recorded_hits=int(df.covered.sum()),
                symmetric_hits=int(normal.sum()), changed_membership=int(saved.ne(normal).sum()),
                flipped_control=int(saved.ne(changed).sum()))


def defaults():
    names = {
        "CollaborativeTMLEMethod": "strategy preorder ordering candidates selection_folds selection_inner_folds loss penalty selection_estimand oat_design lambdas treatment_candidates selection_split patience",
        "DRTMLEMethod": "guard reduction reduced_outcome_learner reduced_treatment_learner reduced_mechanism_residual_learner reduced_crossfit update_order evaluation randomized",
        "AdaptiveIPTWMethod": "form reduced_outcome_learner",
        "AdaptiveTMLEMethod": "form working_basis source_learner force_arm",
        "EPMethod": "sieve final_learner",
        "IPWMethod": "normalization",
        "ParametricGFormulaMethod": "n_draws n_derivative_draws covariate_types covariate_learner hazard_learner",
        "GComputationMethod": "", "RieszTMLEMethod": "representer", "TMLEMethod": "",
    }
    values = {}
    for name, fields in names.items():
        method = getattr(c, name)()
        values[name] = {key: repr(getattr(method, key)) for key in fields.split()}
        values[name].update(enabled=method.cross_fitting.enabled,
                            folds=method.cross_fitting.n_folds, targeting=type(method.targeting).__name__)
    assert values["AdaptiveTMLEMethod"]["folds"] != values["TMLEMethod"]["folds"]
    assert values["IPWMethod"]["enabled"] != values["TMLEMethod"]["enabled"]
    return values


def inspect_question(frame):
    with contextlib.redirect_stdout(io.StringIO()) as stream:
        effect = point(frame)
    identified = str(effect.summary())
    assert "Causal question" in identified
    bound = inspect.signature(effect.summary)
    bound.bind(detail="full")
    try:
        bound.bind(unknown_detail="full")
    except TypeError:
        pass
    else:
        raise AssertionError("bad argument undetected")
    continuous = frame.assign(response=frame.response + frame.u / 7 + frame.v / 13)
    eq = point(continuous)
    return dict(printed=stream.getvalue(), result=type(effect).__name__,
                signature=str(bound), summary=type(effect.summary()).__name__,
                bad_keyword_rejected=True, question=str(eq.summary(detail="full")),
                methods=str(eq.available_methods().summary()), raw=repr(eq))


def point(frame):
    return c.CausalStudy(frame, design=c.PointTreatment(
        outcome="response", treatment="offer", adjustment=("u", "v"))).identify(c.ATE(reference=0))


def plan(effect, **kwargs):
    result = effect.planned_fits(random_state=SEED, **kwargs)
    return dict(result=type(result).__name__, fits=int(result.total_fits),
                candidates=int(result.total_candidate_fits), factors=result.multipliers,
                searches=result.searches)


def trial(frame, method):
    d = c.TrialWithExternalData(outcome="response", treatment="offer",
                                adjustment=("u", "v"), source="trial")
    effect = c.CausalStudy(frame, design=d).identify(c.TrialATE(population="trial"))
    return plan(effect, **({} if method is None else dict(method=method)))


def survival(frame):
    d = c.TimeToEvent(time="day", event="code", treatment="offer", baseline=("u", "v"),
                      grid="continuous", causes={1: "primary", 2: "other"})
    e = c.CausalStudy(frame, design=d).identify(c.RegimeContrast(
        {"active": 1, "usual": 0}, reference="usual", horizons=(3, 5)))
    r = e.estimate(random_state=SEED, cross_fit=False)
    annotations = [str(inspect.signature(bound).return_annotation)
                   for bound in (c.CausalStudy.estimate, c.IdentifiedEffect.estimate)]
    return dict(actual=type(r).__name__, annotations=annotations, curve_rows=len(r.curve()),
                included=[type(r).__name__ in v for v in annotations])


def fit(frame, strategy):
    models = c.ModelSpec(outcome_learner=LinearRegression(),
                         treatment_learner=LogisticRegression(max_iter=1000))
    if strategy == "derivative":
        method = c.CollaborativeTMLEMethod(
            models=c.ModelSpec(outcome_learner=LinearRegression()),
            strategy=strategy, lambdas=(.031, .013))
    elif strategy == "greedy":
        method = c.CollaborativeTMLEMethod(models=models)
    else:
        method = c.AdaptiveIPTWMethod(models=models)
    effect = point(frame)
    r = effect.estimate(method=method, random_state=SEED)
    e = r["ate"]
    out = dict(result=type(r).__name__, parameter=type(e).__name__, psi=float(e.psi),
               status=str(r.inference_status), support=e.support.label,
               columns=list(r.to_frame().columns), plugin_std_error=float(e.plugin_std_error),
               plugin_interval=list(map(float, e.plugin_interval)))
    for key in ("ci", "std_error", "pvalue"):
        try:
            out[key] = getattr(e, key)
        except c.CleverlyError as exc:
            out[key] = [type(exc).__name__, str(exc)]
    if strategy == "derivative":
        record = r.extra["ctmle"]
        text = str(record.summary())
        out.update(record=type(record).__name__, penalties=record.penalties, text=text)
        def rows(s):
            return re.findall(r"^[ \t]*(\d+)[ \t]+0\.031[ \t]+0\.013[ \t]*$", s, re.M)
        out.update(pair_rows=rows(text), swapped=rows(text.replace("0.031", "0.013")))
    return out


assert __debug__ and kind in ("source", "wheel") and sys.flags.isolated
assert git(".", "rev-parse", "HEAD") == revision and git(root, "rev-parse", "HEAD") == PIN
assert git(root, "status", "--porcelain") == ""
assert metadata.version("cleverly") == "0.2.11"
if kind == "source":
    assert pkg == root / "src/cleverly"
else:
    assert pkg.parent.name == "site-packages" and pkg.is_relative_to(Path(sys.prefix).resolve())
    assert not pkg.is_relative_to(root)
threads = {k: os.environ[k] for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
           "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "POLARS_MAX_THREADS")}
assert set(threads.values()) == {"1"}
original = fresh()
changed = original.copy()
changed.loc[0, "response"] ^= 1
expected_hash = identity(original)
assert identity(changed) != expected_hash
emit("identity", revision=revision, pin=PIN, install=kind, package=pkg.parts[-2:],
     source_files={k: digest(pkg / k) for k in ["study.py", "methods.py", "riesz/adapters.py"]},
     python=platform.python_version(), threads=threads,
     versions={k: metadata.version(k) for k in ("cleverly", "numpy", "pandas", "scipy", "scikit-learn")},
     n=len(original), seed=SEED, hash=expected_hash, changed_hash=identity(changed))

cases = [
    ("saved", "all archived readings true, all counterclaims false", lambda f: saved_claims()),
    ("defaults", "settings.md:173-273 and special RieszTargeting", lambda f: defaults()),
    ("question", "identify returns silently, summary and catalogue differ", inspect_question),
    ("trial_default", "5 folds, ATMLE", lambda f: trial(f, None)),
    ("trial_named", "matches omitted method", lambda f: trial(f, "atmle")),
    ("trial_tmle", "typed refusal", lambda f: trial(f, "tmle")),
    ("riesz_native", "returns plan", lambda f: plan(point(f), method=c.RieszTMLEMethod(
        targeting=c.RieszTargeting(max_iter=23)))),
    ("riesz_keyword", "matches native", lambda f: plan(point(f), method="riesz_tmle", max_iter=23)),
    ("riesz_generic", "plan or typed refusal, test for raw submodel error",
     lambda f: plan(point(f), method=c.RieszTMLEMethod(targeting=c.Targeting(max_iter=23)))),
    ("survival", "ContinuousSurvivalResult in both annotations", survival),
    ("greedy", "withheld, plug-in diagnostics", lambda f: fit(f, "greedy")),
    ("derivative", "ordinary inference and 10 declared pairs", lambda f: fit(f, "derivative")),
    ("adaptive", "estimated_mechanism_plugin, withheld", lambda f: fit(f, "adaptive")),
]
if kind == "source":
    cases.insert(0, ("canonical", "1519 stored, 1517 symmetric if prose is current",
                     lambda f: audit_study()))
errors = []
for label, expected, run in cases:
    frame = original.copy(deep=True)
    assert identity(frame) == expected_hash
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            value = run(frame)
            json.dumps(value, allow_nan=False)
        except Exception as exc:
            value = dict(exception=type(exc).__name__, typed=isinstance(exc, c.CleverlyError),
                         message=str(exc))
            if not (label == "trial_tmle" and value["typed"]) and label != "riesz_generic":
                errors.append(label)
        restored = identity(frame) == expected_hash
        if not restored:
            errors.append(label + ":mutation")
        emit(label, expected=expected, observed=value, unchanged=restored,
             warnings=[[w.category.__name__, str(w.message)] for w in seen])
emit("end", cases=len(cases), errors=errors)
sys.exit(int(bool(errors)))
