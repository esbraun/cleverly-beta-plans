"""Which arm of shared_g1 raises on the draws of the MLE probe: NICE, LTMLE or IPSI.

Run from the cleverly checkout: PYTHONPATH=. python arm_failures.py <draws>
"""
import sys
import warnings

from joblib import Parallel, delayed

from cleverly.exceptions import DataError
from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
from tests.studies.evidence.seeds import stream_seed


def one(r):
    warnings.simplefilter("ignore")
    law, n, _ = p.FIT_SETS["shared_g1"]
    frame = p.draw(law, n, stream_seed(p.STUDY, "design_mle", "shared_g1", r))
    out = {}
    for method in ("ltmle", "ipsi"):
        try:
            s.fit(method, law, frame)
        except DataError:
            out[method] = 1
    try:
        s.fit("nice", law, frame, seed=p.simulation_seed("shared_g1", 2_000_000 + r), static_only=False)
    except DataError:
        out["nice"] = 1
    return out


if __name__ == "__main__":
    draws = int(sys.argv[1])
    res = Parallel(n_jobs=4)(delayed(one)(r) for r in range(draws))
    for arm in ("nice", "ltmle", "ipsi"):
        print(arm, sum(x.get(arm, 0) for x in res), "of", draws)
