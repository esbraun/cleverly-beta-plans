"""Refit recorded three-arm samples. Arguments: source tree, tests tree, output, part, parts.

Run with (main, main), (main, branch) and (branch, branch); compare with live_cmp.py."""
import json, sys, warnings
src, tests, out, part, parts = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
sys.path[:0] = [src + "/src", tests]
import numpy as np
import cleverly
from tests.studies import point_survival_properties as p
assert cleverly.__file__.startswith(src) and p.__file__.startswith(tests)
TAIL = [84, 97, 124, 305, 986, 1364, 1417, 1585]
rest = np.random.default_rng(354).choice([i for i in range(1600) if i not in TAIL], 72, replace=False)
ids = sorted(TAIL + [int(i) for i in rest])[part::parts]
def rec(e):
    s = e.support
    d = dict(psi=float(e.psi).hex(), se=float(e.std_error).hex(), ci=[float(x).hex() for x in e.ci],
             p=None if e.pvalue is None else float(e.pvalue).hex(), ic=np.asarray(e.influence_curve).tobytes().hex()[:4000],
             label=s.label, reason=s.reason, evidence=list(s.evidence), row=s.row, inference=str(e.inference))
    d["cols"] = sorted({(r.visit, r.columns) for r in s.width.ratios}) if s.width else None
    d["components"] = [rec(c) for c in e.components or ()]
    return d
with open(f"{out}.{part}", "w") as f:
    for i in ids:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = p.fit_label("three_arm_t3", p.common.THREE_ARM.draw(2000, p._seed("interval_calibration", "three_arm_t3", i)),
                            configuration="both_correct", n_folds=1, simultaneous=False)
        f.write(json.dumps(dict(i=i, est={k: rec(v) for k, v in r.estimates.items()},
            rep={k: rec(v) for k, v in r.repeats[0].estimates.items()},
            warn=sorted(str(x.message) for x in w), fitwarn=[(x.category if isinstance(x.category, str) else x.category.__name__, x.message, x.count) for x in r.fit_warnings], limits=list(r.estimates["ate_regimen[arm2 vs arm0 @ t=3]"].support.limits))) + "\n")
