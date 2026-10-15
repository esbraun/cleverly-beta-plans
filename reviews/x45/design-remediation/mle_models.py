"""MLE existence of the NICE models: the share of draws on which every GLM of the book converges.

``python mle_models.py <draws> <law:n,...> <jobs>``.  Only the models are fitted (the exact-terms
hook returns zeros, so no history is simulated).  A draw fails on a DataError.  One JSON per
(law, n, draws) is written under mle/.  Run with PYTHONPATH=. from the cleverly checkout.
"""
import json
import sys
import time
import warnings
from pathlib import Path

from joblib import Parallel, delayed

from cleverly.exceptions import DataError
from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
from tests.studies.evidence.seeds import stream_seed
from tests.unit.test_parametric_gformula_design import _fit_book

OUT = Path(__file__).resolve().parent / "mle"


def one(law: str, n: int, r: int) -> int:
    warnings.simplefilter("ignore")
    frame = p.draw(law, n, stream_seed(p.STUDY, "design_mle_models", law, n, r))
    try:
        _fit_book(law, frame)
        return 0
    except DataError:
        return 1


if __name__ == "__main__":
    draws = int(sys.argv[1])
    jobs = int(sys.argv[3])
    OUT.mkdir(exist_ok=True)
    for item in sys.argv[2].split(","):
        law, n = item.split(":")
        path = OUT / f"models_{law}_{n}_{draws}.json"
        if path.exists():
            continue
        t = time.perf_counter()
        res = Parallel(n_jobs=jobs)(delayed(one)(law, int(n), r) for r in range(draws))
        path.write_text(json.dumps({"law": law, "n": int(n), "draws": draws, "failures": int(sum(res)), "seconds": time.perf_counter() - t}))
        print(law, n, draws, sum(res), round(time.perf_counter() - t, 1), flush=True)
