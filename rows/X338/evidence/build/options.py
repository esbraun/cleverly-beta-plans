"""Cross support strata, clusters, sampling weights and missing outcomes without resampling seeds."""

import sys, json, itertools, warnings
from pathlib import Path
import numpy as np
import cleverly
from cleverly.longitudinal import LTMLE, SDR, BlipProjection
from cleverly.longitudinal.estimator import _refit_bound, _fitted_replay_matches
from cleverly.learners import GLM
from cleverly.msm import MSM
from compare import P, design, strat, law, record
from cleverly.estimators.serialize import loads, dumps

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")


def check(f):
    back = loads(dumps(f))
    for name, item in f.estimates.items():
        other = back.estimates[name]
        for field in ("first_order_curve", "omission_centring", "omitted_curve", "influence_curve"):
            np.testing.assert_array_equal(getattr(item, field, None), getattr(other, field, None))
        assert item.inference == other.inference and item.support == other.support
    for draw in back.repeats:
        same = _refit_bound(back, draw, back.config.g_bounds)
        assert _fitted_replay_matches(back, draw, same)
        for name, item in draw.estimates.items():
            assert item.bound_ratio == same.estimates[name].bound_ratio
            assert item.omission_reach == same.estimates[name].omission_reach
        _refit_bound(back, draw, (1e-6, 1.0))


path = Path(sys.argv[1])
all_rows = {}
for bits in itertools.product([0, 1], repeat=4):
    strata, groups, weighted, missing = bits
    name = "".join(map(str, bits))
    rng = np.random.default_rng(83)
    frame = law(2400, rng)
    frame["id"] = np.arange(len(frame)) % 60
    frame["wt"] = rng.uniform(0.2, 1.8, len(frame))
    frame.loc[::17, "wt"] = 0.0
    roles = dict(
        outcome="Y", treatment=["A1", "A2"], baseline=["S", "W"], time_varying=[[], ["L2"]]
    )
    if groups:
        roles["id"] = "id"
    if weighted:
        roles["weights"] = "wt"
    if missing:
        frame["C1"] = (rng.random(len(frame)) < 0.75).astype(float)
        frame["C2"] = (rng.random(len(frame)) < 0.9).astype(float)
        frame.loc[frame.C1 == 0, ["A2", "L2", "C2"]] = np.nan
        frame.loc[frame.C2 != 1, "Y"] = np.nan
        roles["censoring"] = ["C1", "C2"]
    kwargs = dict(
        n_folds=1,
        simultaneous=False,
        random_state=1,
        g_bounds=(0.12, 1.0),
        outcome_learner=GLM(),
        treatment_learner=GLM(),
        pseudo_learner=GLM(),
    )
    model = MSM(
        design=strat if strata else design,
        terms=("S0", "S1", "a0", "a1") if strata else ("1", "diff"),
        design_kind="known",
    )
    for engine in (LTMLE, SDR):
        for proj in (True, False):
            opts = dict(msm=model, reference=None) if proj else dict(reference="never")
            key = name + "/" + engine.__name__ + ("/proj" if proj else "/plans")
            f = engine(P, **kwargs, **opts, n_bootstrap=2).fit(frame, **roles)
            assert f.bootstrap is not None
            check(f)
            all_rows.update(record(key, f))
    f = BlipProjection(features={2: ["S" if strata else "W"]}, **kwargs).fit(frame, **roles)
    back = loads(dumps(f))
    for node in back.node_fits:
        check(node)
    changed = back.estimator.refit(back.data, g_bounds=(1e-6, 1.0))
    assert back.estimates.keys() == changed.estimates.keys()
    all_rows.update(record(name + "/blip", f))
    print(name, len(all_rows), flush=True)
    path.write_text(json.dumps(all_rows, default=lambda x: x.item()), encoding="utf8")
if len(sys.argv) > 2:
    old = json.loads(Path(sys.argv[2]).read_text())
    assert all_rows.keys() == old.keys()
    for name, r in all_rows.items():
        hit = r["R"] is not None and r["R"] < 0.95 and r["H"] >= 0.65
        keys = ["psi", "curve", "spread"] + ([] if hit else ["ci", "status", "label", "public"])
        if old[name]["ci"] != r["ci"]:
            print("LIMITS", name, old[name]["status"], r["status"])
        for k in keys:
            assert old[name][k] == r[k], (name, k)
        if old[name]["public"] and not r["public"]:
            print("LOST", name, r["R"], r["H"])
    print("matched", len(all_rows))
