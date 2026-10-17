"""Mean SE share of each D-term kind at the calibration size, over DRAWS design draws per law."""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed

from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
from tests.studies.evidence.seeds import stream_seed

sys.path.insert(0, str(Path(__file__).resolve().parent))
import term_shares_lib as lib  # noqa: E402

DRAWS = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def one(law, r):
    warnings.simplefilter("ignore")
    frame = p.draw(law, s.CALIBRATION_N, stream_seed(p.STUDY, "design_terms", law, r))
    fit, out = lib.pieces(law, frame, seed=r)
    return {
        "|".join(str(x) for x in key): lib.shares(curves)[0] for key, curves in out.items()
    }


if __name__ == "__main__":
    result = {}
    for law in s.LAWS:
        runs = Parallel(n_jobs=4)(delayed(one)(law, r) for r in range(DRAWS))
        keys = runs[0].keys()
        result[law] = {
            key: {kind: float(np.mean([run[key][kind] for run in runs])) for kind in runs[0][key]}
            for key in keys
        }
        print(law, flush=True)
        for key, kinds in result[law].items():
            print("  ", key, {k: round(v, 3) for k, v in kinds.items()})
    json.dump(result, open(Path(__file__).resolve().parent / "term_shares.json", "w"), indent=1)
