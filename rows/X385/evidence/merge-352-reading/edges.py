"""Exercise the join on public estimates and with controlled missing records."""

from dataclasses import replace
from unittest.mock import patch

from cleverly.exceptions import CapabilityError
from cleverly.inference import influence as inf
from cleverly.inference._hidden import hidden_variance
from cleverly.inference.multiplier import band_member
from cleverly.inference.results import estimate_covariance, smooth_contrast
from matrix import TMLE, LogisticRegression, build, diff, dumps, frame, loads, np, tree

assert tree == "tmle"
for route in ("long", "rule", "coin"):
    f = loads(dumps(build(route, hit=True)))
    names = [k for k, e in f.estimates.items() if e.scale == "level"]
    sides = []
    for order in (names, names[::-1]):
        args = {"n": f.n, "alpha": 0.10}
        d = smooth_contrast(f.estimates, diff, order, **args)
        fresh = smooth_contrast({k: f[k] for k in order}, diff, order, **args)
        assert (
            d._restored and fresh._restored and d._contrast is fresh._contrast is None
        )
        assert not band_member(d)
        a, b = d.components
        assert a._record is f[order[0]]._record and b._record is f[order[1]]._record
        h = hidden_variance(a._record, b._record, 0.10, require_group=True)
        assert h == d._added == fresh._added and h != f.contrast(diff, order)._added
        assert d._added == d._hidden
        np.testing.assert_allclose(fresh.ci, d.ci, atol=1e-9)
        np.testing.assert_allclose(
            estimate_covariance({"d": d}, None)[0, 0], d.std_error**2
        )
        sides.append(d)
        for value in [np.nan, -0.1, np.inf, 0.0]:
            with patch.object(inf, "hidden_variance", return_value=value):
                x = replace(d)
                assert x.supplies_inference == (value == 0) and x._added == 0
        assert not smooth_contrast(
            {"d": d}, lambda p: 2 * p[0], ["d"], **args
        ).supplies_inference
        for kind in ("rr", "or"):
            r = f.ratio(*order, kind=kind)
            assert (
                r._contrast is not None and not r.supplies_inference and r._added == 0
            )
            try:
                _ = r.ci
            except CapabilityError:
                pass
            else:
                raise AssertionError(kind)
    np.testing.assert_allclose(sides[0].ci, -np.array(sides[1].ci[::-1]), atol=1e-9)
    print(route, "new alpha, records, loss guards, both orders OK", sides[0].ci)
for reverse in (False, True):
    for missing in (False, True):
        d = frame(False, False)
        d.A = (d.index % 49 == 0).astype(int)
        d.Y = ((d.index * 29 % 97 < 5) & (d.A == 0)).astype(float)
        extra = {}
        if missing:
            d["R"] = (d.index % 19 != 0).astype(int)
            d.loc[d.R == 0, "Y"] = np.nan
            extra["delta"] = "R"
        if reverse:
            d.A = 1 - d.A
        name = "ey1" if reverse else "ey0"
        f = (
            TMLE(
                estimands=(name, "ey_obs", "par", "paf"),
                cross_fit=False,
                reference=int(reverse),
                alpha_sig=0.1,
                random_state=7,
                simultaneous=False,
                outcome_learner=LogisticRegression(),
                treatment_learner=LogisticRegression(),
                missingness_learner=LogisticRegression(),
            )
            .fit(d, outcome="Y", treatment="A", covariates=["W", "V"], **extra)
            .single()
        )
        f = loads(dumps(f))
        arm, obs = f[name], f["ey_obs"]
        assert arm._record.response is None and obs._record.response is not None
        assert arm._record.compatible(obs._record)
        for k, slopes in [
            ("par", (-1.0, 1.0)),
            ("paf", (-1 / obs.psi, arm.psi / obs.psi**2)),
        ]:
            e = f[k]
            h = hidden_variance(arm._record, obs._record, 0.1, slopes)
            assert h > 0 and h == hidden_variance(
                obs._record, arm._record, 0.1, slopes[::-1]
            )
            np.testing.assert_allclose([e._added, e.std_error**2], [h, e.variance + h])
            print(k, "ref", int(reverse), "missing", missing, "H", e._added)
print("record checks passed")
