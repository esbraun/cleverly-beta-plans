"""Hash status, float bytes, support and warning text on unaffected surfaces."""

import hashlib
import warnings
from event import example
from tests.unit.test_constant_level import fit, panel
import numpy as np


def digest(x):
    return hashlib.sha256(repr(x).encode()).hexdigest()


for name, fn in [
    ("cost", lambda: fit(panel())),
    ("binary", lambda: fit(panel(0, True), binary=True)),
    ("ordinary", lambda: fit(panel(0, True).assign(Y=np.arange(600) % 2), binary=True)),
    ("hazard", lambda: example(0.3)),
]:
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = fn()
        vals = []
        for k, e in r.estimates.items():
            if name == "hazard" and e._level_hits:
                continue
            vals.append(
                (
                    k,
                    e.inference,
                    e.influence_curve.tobytes(),
                    np.array(
                        [
                            e.psi,
                            e.variance,
                            e.plugin_std_error,
                            *e.plugin_interval,
                            e._added,
                        ]
                    ).tobytes(),
                    e.support,
                )
            )
        print(
            name,
            len(vals),
            digest(vals),
            digest([(x.category.__name__, str(x.message)) for x in w])
            if name != "hazard"
            else "changed warning set",
        )
