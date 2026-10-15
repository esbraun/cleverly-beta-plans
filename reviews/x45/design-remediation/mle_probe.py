"""MLE existence probe: the share of draws on which every fit of a fit set runs.

``python mle_probe.py <draws> <fit_set,...> <jobs>``.  A draw fails when ``fit_set_rows`` raises
a DataError.  One JSON per (fit set, draws) is saved under mle/, and a rerun skips it.
"""
import json
import sys
import time
import warnings
from pathlib import Path

from joblib import Parallel, delayed

from cleverly.exceptions import DataError
from tests.studies import parametric_gformula_properties as p
from tests.studies.evidence.seeds import stream_seed

OUT = Path(__file__).resolve().parent / "mle"


def one(fit_set, r):
    warnings.simplefilter("ignore")
    law, n, _ = p.FIT_SETS[fit_set]
    frame = p.draw(law, n, stream_seed(p.STUDY, "design_mle", fit_set, r))
    try:
        p.fit_set_rows(fit_set, 2_000_000 + r, frame)
        return 0
    except DataError:
        return 1


if __name__ == "__main__":
    draws = int(sys.argv[1])
    sets = sys.argv[2].split(",")
    jobs = int(sys.argv[3])
    OUT.mkdir(exist_ok=True)
    for fit_set in sets:
        path = OUT / f"{fit_set}_{draws}.json"
        if path.exists():
            continue
        t = time.perf_counter()
        res = Parallel(n_jobs=jobs)(delayed(one)(fit_set, r) for r in range(draws))
        path.write_text(
            json.dumps(
                {
                    "fit_set": fit_set,
                    "law": p.FIT_SETS[fit_set][0],
                    "n": p.FIT_SETS[fit_set][1],
                    "draws": draws,
                    "failures": int(sum(res)),
                    "seconds": time.perf_counter() - t,
                }
            )
        )
        print(fit_set, draws, sum(res), round(time.perf_counter() - t, 1), flush=True)
