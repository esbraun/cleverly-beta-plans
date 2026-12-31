"""Run inside each checkout with that checkout on PYTHONPATH."""
import hashlib
from pathlib import Path
from unittest.mock import patch
import warnings
import cleverly
import numpy as np

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
tree = Path.cwd().name
print("verified", tree, flush=True)
warnings.simplefilter("ignore")
from cleverly.inference.results import transform_estimate
from cleverly.inference.delta import Transform
from cleverly.estimators.serialize import dumps, loads


def digest(label, *values):
    h = hashlib.sha256()

    def add(x):
        if isinstance(x, dict):
            for k in sorted(x):
                add(k)
                add(x[k])
        elif isinstance(x, (tuple, list)):
            for v in x:
                add(v)
        elif isinstance(x, (str, bool)) or x is None:
            h.update(repr(x).encode())
        else:
            a = np.asarray(x, dtype="<f8")
            h.update(str(a.shape).encode())
            h.update(a.tobytes())
        h.update(b"|")
    add(values)
    print(label, h.hexdigest(), flush=True)


def fields(e):
    return [e.name, e.psi, e.variance, e.influence_curve, e.plugin_std_error,
            e.plugin_interval, e.inference, e.support.label, e.variance_source,
            e.wald_test(0.5).pvalue if e.supplies_inference else None, e._added, e._flag]


if tree != "x352":
    from tests.unit import test_longitudinal_incidence_total as inc
    from tests.unit import test_log_ratio_inference as lr
    from tests.unit import test_coefficient_bound as cb
    for proj in (True, False):
        f = lr.studyfit(lr.sample(79), proj, {}, {})
        digest("known-" + str(proj), [fields(e) for e in lr.rows(f, proj)])
    for engine in (cb.LTMLE, cb.SDR):
        f = cb.weighted(engine, 5)
        e = f["msm_regimen[diff]"]
        assert not e.supplies_inference
        digest(engine.__name__, fields(e), e.omitted_curve, e.first_order_curve,
               e.omission_centring, e.bound_ratio, e.omission_reach)
    for kind, opts in [("plain", {}), ("cluster", {"id": "cl"}), ("hazard", {"hazard": True})]:
        r = inc.fit(inc.panel(), **opts)
        for obj in (r, loads(dumps(r))):
            a = obj[inc.names()[0]]
            if tree == "tmle" and kind == "hazard":
                with patch("cleverly.inference.results.policy_contrast", lambda e, *a, **kw: e):
                    control = inc.total(obj)
                digest(kind + "-off" + ("-load" if obj is not r else ""), fields(control),
                       [fields(map_to) for map_to in (
                           transform_estimate(a, Transform.log()),
                           transform_estimate(a, Transform.logit()),
                           transform_estimate(control, Transform.log()))])
            t = inc.total(obj)
            out = []
            for e in [a, t]:
                for tr in (Transform.log(), Transform.logit()) if e is a else (Transform.log(),):
                    m = transform_estimate(e, tr, cluster=obj.data.cluster)
                    assert m._incidence == e._incidence and e._incidence
                    assert m.inference == e.inference
                    out.append(fields(m))
            digest(kind + ("-load" if obj is not r else ""), fields(t), out)

if tree != "main":
    from tests.studies import policy_ratio_interval as s
    score = s._read
    captured = []

    def record(e, *args, **kwargs):
        captured.append(fields(e))
        return score(e, *args, **kwargs)

    s._read = record
    for cell in s.READS:
        captured.clear()
        rng = np.random.default_rng([753011, list(s.READS).index(cell)])
        if cell.startswith("paf") or cell == "tilt_few":
            rows = s._attributable(cell, rng, 753012)
        elif cell in s.MEDIATION:
            rows = s._mediation(cell, rng, 753013)
        else:
            rows = s._ratio(cell, rng)
        assert set(rows) == set(s.READS[cell])
        assert not any(x["lost"] for x in rows.values())
        assert len(captured) == len(rows)
        digest(cell, rows, captured)
