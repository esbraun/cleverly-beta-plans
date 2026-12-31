"""Run from base, then tmle. Compare arrays on the same stack, including surviving draws."""

import hashlib, json, warnings
from pathlib import Path
import numpy as np
import cleverly
from cleverly import msm
from cleverly.estimators.serialize import dumps, loads
from tests.unit import test_projection_fold_rank as folds, test_replicate_projection_fits as rep
from tests.unit import test_blip_projection_exact as blip
from tests.unit import test_msm_node_tiles as tiles

tree = Path.cwd().name
assert Path(cleverly.__file__).is_relative_to(Path.cwd())
root = Path(__file__).parent
record = {}
reports = {}


def array(name, value):
    a = np.asarray(value)
    assert not a.dtype.hasobject, name
    record[name] = [a.dtype.str, list(a.shape), hashlib.sha256(a.tobytes()).hexdigest()]


def estimates(key, values):
    for name, e in values.items():
        tag = key + "/" + name
        for field in ("psi", "ci", "variance", "influence_curve"):
            array(tag + "/" + field, getattr(e, field))
        record[tag + "/status"] = [
            str(e.support.label),
            str(e.inference),
            str(e.reference_df),
            len(e.deciding or ()),
        ]


def point(key, x):
    estimates(key, x.estimates)
    array(key + "/cov", x.covariance())
    for name, f in x.fluctuations.items():
        for field in ("score", "epsilon", "converged", "n_iter"):
            array(key + "/" + name + "/" + field, getattr(f, field))
        for arm, v in f.targeted.arms.items():
            array(key + "/" + name + "/Q" + str(arm), v)
    estimates(key + "/saved", loads(dumps(x)).estimates)
    if x.cv_targeting is not None:
        estimates(key + "/fold", x.cv_targeting.fold_evaluated)
        for name, values in x.cv_targeting.fold_estimates.items():
            array(key + "/foldvalues/" + name, values)


with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    data = folds.frame(np.arange(140))
    for axis in ("identity", "log", "difference", "log_ratio"):
        x = folds.fit(data, targeting_scheme="fold", **folds.AXES[axis]).single()
        point(axis, x)
        estimates(
            axis + "/retarget",
            x.estimator.retarget(x.data, x.nuisance, estimands=tuple(x.config.estimands))[0],
        )
    point("repeat", folds.fit(data, repeats=2, **folds.contrast()).single())
    point(
        "strata",
        folds.fit(
            data.assign(S=np.arange(len(data)) % 2),
            columns={"strata": "S"},
            cross_fit=False,
            **folds.contrast(),
        ).single(),
    )
    for seed, m in [(405, 315), (398, 305), (388, 305)]:
        key = str(seed)
        v = m + np.random.default_rng(seed).normal(size=folds.N)
        x = folds.fit(
            folds.frame([0]).assign(V=v),
            cross_fit=False,
            n_bootstrap=60,
            **folds.msm(additive=True),
        ).single()
        point(key, x)

        def kept(seq):
            a = v[np.random.default_rng(seq).integers(len(v), size=len(v))]
            design = np.vstack(
                [np.column_stack([np.ones_like(a), np.full_like(a, k), a]) for k in (0, 1)]
            )
            return bool(1 / np.linalg.cond(design.T @ design) >= 1e-10)

        keep = np.array([kept(seq) for seq in np.random.SeedSequence(0).spawn(60)])
        b = x.bootstrap
        assert b.n_unidentified == b.n_failed == (int((~keep).sum()) if tree == "base" else 0)
        for name, values in b.draws.items():
            array(key + "/draws/" + name, values if tree == "base" else values[keep])
        reports[key] = dict(
            kept=np.flatnonzero(keep).tolist(),
            failed=b.n_failed,
            ci=x.estimates["msm[V]"].bootstrap.ci,
        )
    for law, node in [(blip.laws.law_p(), 1), (blip.laws.law_q(), 3)]:
        x = blip.fit(law, copies=2)
        estimates(law.name, x.estimates)
        for i, stage in enumerate(x.prefix_fits):
            if stage is not None:
                for field in (
                    "means",
                    "target",
                    "curve",
                    "initial",
                    "targeted",
                    "fold_initial",
                    "lower",
                    "upper",
                    "constant",
                    "clipped_shares",
                ):
                    array(f"{law.name}/{i}/{field}", getattr(stage, field))
    for route in ("LTMLE", "SDR", "IPSI", "hazard"):
        x = rep.ROUTES[route](rep.THIN)
        estimates(route, x.estimates)
        for f in x.msm_fits:
            array(route + "/beta", f.beta)
            array(route + "/curves", f.influence_curves)
    for variance in ("refit", "jackknife"):
        x = rep.spread(rep.THIN, variance, n_folds=5)
        point(variance, x)
        e = rep.named(x, "V")
        array(
            variance + "/refits",
            e.replicate.covariance.values
            if variance == "refit"
            else e.jackknife.covariance.leave_one_out,
        )
    for case in tiles._CASES:
        x = tiles._fit(case)
        estimates("tile/" + case, x.estimates)
    record["warnings"] = [[w.category.__name__, str(w.message)] for w in caught]

# Screen the weighted c1 panel, with the original unoptimized contractions on both trees.
rng = np.random.default_rng(5)
moves = []
raw = []
for m in (0, 100, 250, 300, 305, 310, 315):
    for weight in range(3):
        for _ in range(200):
            z = rng.normal(size=300)
            w = (np.ones(300), np.exp(rng.normal(size=300)), (z > 0).astype(float))[weight]
            w /= w.mean()
            phi = np.stack(
                [np.column_stack([np.ones(300), np.full(300, a), m + z]) for a in (0, 1)], 1
            )
            if 1 / np.linalg.cond(np.einsum("ijp,ijq->pq", phi, phi) / 300) < 1e-10:
                continue
            q = np.stack([0.3 * z, 0.2 + 0.5 * z], 1)
            f = msm.solve_projection(phi, np.ones((300, 2)), q, w)
            if 1 / np.linalg.cond(f.jacobian) >= 1e-10:
                raw.append(np.r_[f.beta, f.jacobian.ravel(), f.score])
            else:
                moves.append([m, *f.beta])
array("weighted raw", raw)
reports["raw"] = len(raw)
reports["refined"] = len(moves)
print(tree, len(record), "fields", len(raw), "raw", len(moves), "refined")
for key in ("405", "398", "388"):
    print(key, reports[key]["failed"], reports[key]["ci"])
for key, obj in [("bytes", record), ("reports", reports), ("moves", moves)]:
    (root / f"{tree}-{key}.json").write_text(
        json.dumps(obj, sort_keys=True) + "\n", encoding="utf8", newline="\n"
    )
if tree == "tmle":
    old = json.loads((root / "base-bytes.json").read_text())
    unequal = [key for key in old.keys() | record.keys() if old.get(key) != record.get(key)]
    print("unequal", len(unequal), unequal[:12])
    d = np.array(moves) - np.array(json.loads((root / "base-moves.json").read_text()))
    assert np.all(d[:, 0] == 0)
    d[:, 1] += np.array(moves)[:, 0] * d[:, 3]
    print("maximum mapped changes", np.max(abs(d[:, 1:]), axis=0))
    assert not unequal and np.max(abs(d)) < 2e-9
