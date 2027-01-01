"""Run from the workspace root. Compare the two JSONL files byte for byte."""

import hashlib
import json
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "merge-352-reading"))
from matrix import build, diff, dumps, loads, read, tree
from cleverly.inference import Transform
from cleverly.inference.results import transform_estimate


def digest(e):
    import numpy as np

    nums = [e.psi, e.variance, e._added, e._hidden, e.plugin_std_error, *e.plugin_interval]
    if e.supplies_inference:
        nums.extend([e.std_error, *e.ci])
    raw = np.asarray(nums, "<f8").tobytes() + np.asarray(e.influence_curve, "<f8").tobytes()
    return [
        e.inference,
        e.interval_scale,
        e.variance_source,
        e.support.label,
        hashlib.sha256(raw).hexdigest(),
        bool(e._restored),
        hashlib.sha256(e.support.reason.encode()).hexdigest(),
    ]


def readings(f):
    result = read(f)
    names = sorted(
        (k for k, e in f.estimates.items() if e.scale == "level"), key=lambda k: -f[k].psi
    )
    if route in ("static", "cluster", "natural", "missing"):
        return {k: digest(e) for k, e in result.items()}
    d = f.contrast(diff, names, gradient=lambda p: [1.0, -1.0])
    result["difference"] = d
    result["direct"] = f.contrast(
        diff, names, gradient=lambda p: [1.0, -1.0], transform=Transform.log()
    )
    if not d._restored:
        result["later"] = transform_estimate(d, Transform.log())
    return {k: digest(e) for k, e in result.items()}


for route in ["static", "cluster", "natural", "missing", "rule", "coin", "long"]:
    for hit, sparse, repeats, alpha in [
        (False, False, 1, 0.05),
        (False, True, 1, 0.1),
        (True, False, 1, 0.05),
        (True, False, 1, 0.1),
        (False, True, 3, 0.05),
        (True, False, 3, 0.1),
    ]:
        with warnings.catch_warnings(record=True) as messages:
            warnings.simplefilter("always")
            f = build(route, hit, sparse, repeats, alpha)
            a = readings(f)
            assert a == readings(loads(dumps(f)))
            notes = [(w.category.__name__, str(w.message)) for w in messages]
            print(
                json.dumps(
                    [
                        route,
                        hit,
                        sparse,
                        repeats,
                        alpha,
                        a,
                        len(notes),
                        hashlib.sha256(json.dumps(notes).encode()).hexdigest(),
                    ]
                ),
                flush=True,
            )
