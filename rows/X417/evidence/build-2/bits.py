"""Compare unchanged fitted routes using only the repository's ordinary fixtures."""

import hashlib
import inspect
import warnings
import runpy
import numpy as np
from cleverly.longitudinal.sequential import constant_levels

ns = runpy.run_path("tests/unit/test_constant_level.py")
exec(inspect.getsource(ns["check_case"]) + "\n    return fitted\n", ns)


def snapshot(label, call):
    with warnings.catch_warnings(record=True) as alerts:
        warnings.simplefilter("always")
        r = call()
    digest = hashlib.sha256()
    for k, e in r.estimates.items():
        digest.update(str((k, e.inference, e.support, e.supplies_inference)).encode())
        digest.update(np.asarray([e.psi, e.variance]).tobytes())
        if e.supplies_inference:
            digest.update(np.asarray(e.ci).tobytes())
        digest.update(np.asarray(e.influence_curve).tobytes())
    for draw in r.repeats:
        for f in draw.fits.values():
            for support in (None, np.arange(r.data.n) % 2 == 0):
                digest.update(str(constant_levels(r.data, f, support=support)).encode())
    digest.update(str([(w.category.__name__, str(w.message)) for w in alerts]).encode())
    print(label, len(r.estimates), digest.hexdigest(), flush=True)


for case in ns["cost"] + ns["events"] + ns["smooth"]:
    for i in [0] if case in ns["smooth"] else [0, 1]:
        snapshot(f"{case}-{i}", lambda: ns["check_case"](case, i))
for engine in ("LTMLE", "SDR", "IPSI"):
    snapshot(engine, lambda: ns["fit"](ns["panel"](), ns[engine], folds=5))
