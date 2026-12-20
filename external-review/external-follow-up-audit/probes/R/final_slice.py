"""R replays for X173–X183. Only verified archived source enters the executors."""
from ast import literal_eval
import hashlib
from importlib import import_module
from pathlib import Path
import sys
from types import ModuleType
from unittest.mock import patch
import warnings

import numpy as np
import pandas as pd

BLOBS = {
    "_law": "5a245b63f46c8171d74ab9b81488ad07e48cb1c8",
    "p06_bands_edges": "17b00e41e21b4324f1aba9c3b97babaec77d2c30",
    "p06_sh_license_gamma": "8439a3b58f85564e090209a25a771c19f866d6a3",
    "p11_tipping_ratio_null": "5ba709653bbc0e6818b7873229faa4b567275832",
    "p04_cache_key_collision": "bfa37ac234c747837eb106812631ca7985e5bf37",
    "p01_score_units": "abe85d8341e9d9f88061e57ede515184afa92113",
    "p02_score_units_witness": "c18b3fefcf1f0bc3b411c05b91a1cdbcce2ae168",
    "p12_score_units_drtmle": "a331f789f484804735799756a361c8c32f7fe815",
    "p13_score_false_failure": "9747e04da23713b3e86dcb521e464008d194497f",
    "p12_g_bounds_label": "da8f101c3345223752a63ff8b284844c6e0e36db",
    "p15_nuisance_bound_label": "df475afea70077fc568deb55e9f237e29ee729a6",
    "q03_step_bound_labels": "1762fb9685c79e86fcd6539a446d7c0d95e497c2",
    "discrete_law_longitudinal_horizon": "bfba69c5c9d46b4ad6049e87b0d41046ea2e6740",
    "longitudinal_horizon_plans": "1139df6ad90b5f7e8395de9777d7ef5dd4cea350",
    "support_cases": "8eae9d45a327bcac0edd0be0fd8007c04b22bdcf",
    "X182-F13": "7ccc7f9c21e3d3aeee4b476f3270cac448b7a446",
    "X182-F18": "329e7abb509eab140efed2aa690791d3780a0f0e",
}


def source(stem):
    ext = ".md" if stem.startswith("X182-") else ".py"
    raw = (directory / (stem + ext)).read_bytes()
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw, usedforsecurity=False).hexdigest()
    if blob != BLOBS[stem]:
        raise ValueError(f"unrecognized {stem} blob {blob}")
    print("source", stem, blob)
    return raw.decode("utf-8")


def change(code, before, after):
    if code.count(before) != 1:
        raise ValueError(f"expected one {before!r} in source")
    return code.replace(before, after)


def replay(name, code, **bindings):
    module = ModuleType(name)
    sys.modules[name] = module
    env = vars(module)
    env.update(bindings)
    with warnings.catch_warnings():
        exec(compile(code, f"archive/{name}.py", "exec"), env)
    return module


def bands():
    replay("_law", source("_law"))
    code = source("p06_bands_edges").split("    # 2. Band validation.")[0]
    code = "\n".join(line for line in code.splitlines()
                     if not line.strip().startswith(("HERE =", "sys.path.insert", "OUT =", "OUT.write_text")))
    code = code[:code.index("    if sys.argv[1:]")] + code[code.index("    g = fit(frame("):]
    print("X173-F1 expect no verdict on ten draws in all nine cases (source n=1000).")
    m = replay("bands_edges", code)
    m.main()
    print("n=400 per finding prose. Expect no verdict including loose plasmode variant.")
    g = m.fit(m.frame(400, 173_960_001), seed=1)
    minimum = m.EquivalenceBands(minimum_draws=10)
    wide = m.EquivalenceBands(bias=50., se_ratio=(0.01, 100.), coverage=(0., 1.), minimum_draws=10)
    for test in ("simulated_outcome", "dummy_outcome", "plasmode"):
        m.run("prose-" + test, g, test, 10, minimum)
    m.run("prose-wide", g, "simulated_outcome", 10, wide)
    m.run("variant-wide", g, "plasmode", 10, wide)
    print("mutation expect L2 verdict when minimum and default-band gates both removed")
    impl = import_module("cleverly.validation.refute")
    with patch.object(impl, "DEFAULT_BAND_REPLICATES", 10), patch.object(
            impl, "calibrated_bands", lambda _: True):
        m.run("mutation-wide", g, "simulated_outcome", 10, wide)
    print("total", len(m.ROWS), "errors", [r["case"] for r in m.ROWS if "error" in r])


def gamma():
    print("X176-F1 expect each row licensed iff Gamma <= 1.5, including the mixed grid.")
    code = source("p06_sh_license_gamma")
    setup, tail = code.split("for grid in ")
    fit = replay("sh", setup).res
    grids = literal_eval(tail.split(":")[0])
    for grid in grids + [(1.5, 1.500001)]:
        b = fit.sensitivity.marginal_bounds(gamma=grid)
        print("grid", grid, "any descriptive", b.limit_descriptive)
        for row in b.rows:
            r = row.limit_reading
            print(row.gamma, row.limit_licensed, r.licensed, r.rung, r.sentence)
        print(b.to_frame().to_string(), b.summary())
        print("mutation, using first label for all rows would license",
              [item.gamma for item in b.rows if b.rows[0].limit_licensed and item.gamma > 1.5])


def tips():
    print("X176-F3 expect ratio defaults equal explicit one for point and CI, "
          "point near ATE crossing. Explicit zero should give no crossing.")
    code = source("p11_tipping_ratio_null").replace("null default 0.0", "null default")
    for name in ("rr", "or"):
        print("ratio", name)
        m = replay("tips_" + name, code.replace('"rr"', f'"{name}"').replace(" rr", " " + name))
        for ci in (False, True):
            print("explicit zero use_ci", ci, m.tipping_gamma(
                m.fit, estimand=name, arm_gamma=m.d, use_ci=ci, null_hypothesis=0.0))
            print("facade default use_ci", ci, m.fit.sensitivity.tipping_gamma(
                estimand=name, arm_gamma=m.d, use_ci=ci))


def cache():
    print("X178-F1 expect identical array and Series answers, one near zero and one near four.")
    code = source("p04_cache_key_collision")
    code = change(code, "    print(kind,", "    means[kind] = [o['refuted_mean'] for o in out]\n    print(kind,")
    m = replay("cache", code, means={})
    print("means", m.means)
    s = pd.Series(m.c1.copy(), index=m.frame.index)
    r = m.fit()
    out = []
    keys = []
    for c in (m.c1, m.c2, m.c1):
        s.iloc[:] = c
        keys.append(repr(s))
        rep = r.diagnostics.refute(tests=("negative_control_outcome",),
                                   negative_control_outcome=s, random_state=21)
        out.append(rep.to_frame()["refuted_mean"].iloc[0])
    print("in-place A/B/A expected", m.means["numpy"] + m.means["numpy"][:1], "observed", out,
          "mutant repr-only key count (expect one)", len(set(keys)))


def score_details(r, c):
    from cleverly.validation import score_check
    rows = {row.name: row for row in score_check(r).rows}
    repeat = r.repeats[0]
    span = repeat.nuisance.scaler.range
    for group, fl in repeat.fluctuations.items():
        for suffix, obj in [("", fl), (" (mechanism)", fl.mechanism), (" (reduced)", fl.reduction)]:
            if obj is None or not np.size(obj.score):
                continue
            row = rows[group + suffix]
            raw = np.max(np.abs(obj.score))
            print("units", c, row.name, "expected", raw * span, "observed", row.score,
                  "threshold", row.threshold, "expected pass", raw * span <= row.threshold,
                  "observed", row.passed, "mutation omitted span", raw, raw <= row.threshold)


def units():
    print("X178-F3 expect every relative fluctuation score in outcome units. "
          "Check validate/assess against the solver records at both c values.")
    for name in ("p01_score_units", "p02_score_units_witness", "p12_score_units_drtmle",
                 "p13_score_false_failure"):
        code = source(name)
        replay(name, code + "\n    check(r, c)\n", check=score_details)
        if name.startswith("p02"):
            # Continuous cross-fitting requires declared bounds. Compare with and
            # without folds under the same fixed scale in both arms.
            fixed = change(code, "targeting=Targeting(", "targeting=Targeting(q_bounds=(-50*c, 50*c), ")
            for enabled in (False, True):
                print("fixed bounds variant, cross-fitting", enabled)
                replay("declared_bounds", change(fixed, "enabled=False", f"enabled={enabled}")
                       + "\n    check(r, c)\n", check=score_details)


def propensity():
    print("X182-F5 expect auto and (0.01,0.99) controls eligible, (0.025,0.975) "
          "eligible on T02, and narrower bounds beyond 0.025 experimental. Inspect competing reasons.")
    code = change(source("p12_g_bounds_label"), "(0.2, 0.8), 0.3):",
                  "(0.2, 0.8), 0.3, (0.025, 0.975), (0.05, 0.95), (0.01, 0.95)):")
    replay("propensity", code + "\n        print('reason', e.support.reason)\n")


def missing():
    print("X182-F7 expect 0.01 control eligible, 0.010001 and higher experimental.")
    code = change(source("p15_nuisance_bound_label"), "(0.01, 0.1, 0.3):",
                  "(0.01, 0.1, 0.3, 0.010001):")
    replay("missing", code + "\n        print('reason', e.support.reason)\n")


def walk():
    print("X182-F10 expect converged default and experimental support for unsolved fits.")
    law = replay("horizon_law", source("discrete_law_longitudinal_horizon"))
    plans = replay("horizon_plans", source("longitudinal_horizon_plans"))
    code = source("q03_step_bound_labels").split("    try:")[0]
    code = "\n".join(line for line in code.splitlines()
                     if not line.startswith(("sys.path.insert", "from tests ")))
    code = change(code, "B = int(sys.argv[1]) if len(sys.argv) > 1 else 0", "B = 0")
    code = change(code, '({}, {"step_bound": 1e-4})',
                  '({}, {"step_bound": 1e-4}, {"step_bound": 5e-5})')
    code += """
    for name, e in r.items():
        print(name, e.psi, e.support.label, e.support.row, e.support.reason)
    check = r.diagnostics.score_equations()
    print("solved", check.passed, check.to_frame().to_string())
"""
    replay("walk", code, law_=law, plans_=plans)


def sample(n):
    code = source("support_cases")
    body = code[code.index("def frame("):code.index("def _roles(")]
    return replay("frame_law", body, np=np, pd=pd).frame(n=n)


def clusters():
    from cleverly.estimators import TMLE
    from cleverly.learners import GLM
    from sklearn.linear_model import LogisticRegression

    finding = source("X182-F13")
    print(finding.split("- Witness")[1].split("- Disposition")[0])
    print("X182-F13 expect unequal extremes experimental. Inspect cluster size vs "
          "sparse arm or small count reasons. Equal sizes as control.")
    for cross_fit, sizes in [(True, (2000,) + (10,) * 199), (False, (18,) + (2,) * 9),
                             (True, (10,) * 200), (False, (10,) * 10),
                             (True, (30,) + (10,) * 199), (False, (18,) + (3,) * 9)]:
        j = len(sizes)
        print("cross_fit", cross_fit, "sizes", sizes[0], "and", j - 1, "of", sizes[-1],
              "max/mean", max(sizes) / np.mean(sizes))
        data = sample(sum(sizes))
        data["cluster"] = np.repeat(np.arange(j), sizes)
        result = TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
                      treatment_learner=GLM(family="binomial"), cross_fit=cross_fit, n_folds=5,
                      estimands=("ate",), simultaneous=False, random_state=0).fit(
                          data, outcome="Y", treatment="A", covariates=["W1", "W2"],
                          id="cluster").single()
        e = result["ate"]
        print("observed", e.psi, e.support.label, e.support.row, e.support.reason)


def assessment():
    from cleverly import CausalStudy, ConditionalContrast, PointTreatment
    from cleverly.bases import Modifiers
    from cleverly.effect_curves import score_assessment_support
    from sklearn.linear_model import LogisticRegression

    finding = source("X182-F18")
    print(finding.split("- Witness:")[1].split("- Promise:")[0])
    print("X182-F18 expect count reason at 200 and 799, size reason for unequal, "
          "800 equal supported. Omitting the unequal flag at 800 is a mutation control.")
    for count, unequal in [(200, None), (200, True), (799, False), (800, False), (800, True)]:
        extra = {} if unequal is None else {"unequal_clusters": unequal}
        result = score_assessment_support(scale="difference", outcome="binary",
                                          known_mechanism=False, weighted=False, clusters=count,
                                          missing=False, arms=2, cross_fitted=True, **extra)
        print(count, extra, [(item.label, item.row, item.evidence, item.reason) for item in result])
    frame = sample(4000)
    frame["S"] = 0.1 + 0.2 * frame.W1
    for move in (False, True):
        ids = np.arange(len(frame)) % 800
        if move:
            ids[1] = 0
        study = CausalStudy(frame.assign(site=ids), design=PointTreatment(
            outcome="Y", treatment="A", adjustment=("W1", "W2"), cluster="site"))
        result = study.identify(ConditionalContrast(Modifiers(["W1"]))).assess_score(
            "S", computed_from=["W1"], score_kind="external", outcome_learner=LogisticRegression(),
            treatment_learner=LogisticRegression(), cross_fit=True, random_state=0)
        print("one row moved", move, "expected", "experimental" if move else "supported",
              "observed", result.status, result.status_reason)


if __name__ == "__main__":
    _, task, archive, revision = sys.argv
    directory = Path(archive)
    print("plans", revision, "task", task)
    np.random.seed(173)
    tasks = (bands, gamma, tips, cache, units, propensity, missing, walk, clusters, assessment)
    {func.__name__: func for func in tasks}[task]()
    print("finished", task)
