"""Byte fingerprints on seeded public fits, numeric comparisons on linear reductions."""

import hashlib, sys, json, warnings
from pathlib import Path
import numpy as np
import cleverly
from sklearn.linear_model import LinearRegression
from tests.unit import test_keep_learners as k, _capability_sweep_support as sweep
from tests.unit.test_drtmle_projection_once import build, sample, point, se, fluct

tree = sys.argv[1]
here = Path(__file__).resolve().parent
assert Path(cleverly.__file__).parts[-4] == tree
print(tree, "src/cleverly/__init__.py")
warnings.simplefilter("ignore")
out = {}


def record(name, r):
    h = hashlib.sha256()
    count = 0
    for key, value in k._numbers(k._results(r)):
        a = np.asarray(value)
        assert not a.dtype.hasobject
        h.update(str((key, a.dtype.str, a.shape)).encode())
        h.update(a.tobytes())
        count += 1
    assert count > 3, name
    out[name] = [count, h.hexdigest()]
    print(name, *out[name], flush=True)


for known in [True, False]:
    for mode in ["sample", "pooled", "foldwise"]:
        options = dict(
            cross_fit=mode != "sample",
            n_folds=3,
            reduced_crossfit="pooled" if mode == "pooled" else "foldwise",
        )
        record(f"empty-{known}-{mode}", build(sample(), known, guard=(), **options))
for name in sorted(k.CASES):
    if name.startswith("drtmle:"):
        record(name, k.CASES[name](False, 1))
for name in """ordinary projection projection+bootstrap projection+strata projection+missing_treatment projection+ctmle_oat ctmle_greedy ctmle_lasso ctmle_ordered iptw iptw_known atmle drtmle drtmle+missing drtmle+missing+multi_arm drtmle+composite drtmle+missing_treatment+multi_arm drtmle+missing_treatment+id drtmle_companion replicate_drtmle_known tmle_two_phase tmle_case_control learned_rule_ep_learner optimal_rule sdr ltmle ipsi gcomp ipw gformula survival_drtmle survival_ctmle competing continuous_survival continuous_longitudinal snmm blip_projection dose_response mediation_interventional mediation_natural exposure_ranking""".split():
    if name == "sdr":
        from cleverly.longitudinal import SDR

        frame, _ = sweep.make_longitudinal(n=400, seed=12)
        record(
            name,
            SDR(
                {"always": 1, "never": 0},
                reference="never",
                **sweep._longitudinal_settings(n_folds=5),
            ).fit(frame, **sweep.LONGITUDINAL_COLUMNS),
        )
    else:
        record(name, sweep.KINDS[name].fit())
record("structural", k.CASES["structural"](False, 1))
linear = {}
for known in [True, False]:
    for mode in ["sample", "pooled", "foldwise"]:
        for degree in [1, 3]:
            params = (
                {}
                if degree == 3
                else dict(
                    reduced_outcome_learner=LinearRegression(),
                    reduced_mechanism_residual_learner=LinearRegression(),
                )
            )
            for origin in (0, 98.2):
                f = sample()
                f["X"] = origin + 0.9 * f.V
                # Keep the primary columns fixed. Use a function of V, W.
                from cleverly.bases import UserBasis, Modifiers
                from cleverly.effect_modification import EffectModification

                basis = UserBasis(
                    lambda x: np.column_stack(
                        (np.ones(len(f)), origin + 0.9 * x["V"], x["W"])
                    ),
                    ("const", "v", "w"),
                    ("V", "W"),
                    "known",
                )
                r = build(
                    f,
                    known,
                    cross_fit=mode != "sample",
                    n_folds=3,
                    reduced_crossfit="pooled" if mode == "pooled" else "foldwise",
                    effect_modification=EffectModification(
                        basis, Modifiers(["V", "W"])
                    ),
                    **params,
                )
                linear[str((known, mode, degree, origin))] = [
                    point(r).tolist(),
                    se(r).tolist(),
                    [e.ci for e in r.estimates.values() if e.supplies_inference],
                ]
path = here / ("bytes-" + tree + ".json")
path.write_text(json.dumps([out, linear], indent=1) + "\n", newline="\n")
if tree == "tmle":
    base, raw = json.loads((here / "bytes-base.json").read_text())
    print("byte differences", [k for k in out if out[k] != base[k]])
    print(len(out), sum(x[0] for x in out.values()))
    for j, label in enumerate(["point", "SE", "CI"]):

        def delta(k):
            return abs(np.array(linear[k][j]) - np.array(raw[k][j]))

        print(
            label,
            "absolute",
            max((delta(k).max(), k) for k in raw if delta(k).size),
            "SE",
            max(((delta(k).T / raw[k][1]).max(), k) for k in raw if delta(k).size),
        )
    assert base == out
