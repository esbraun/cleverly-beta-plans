"""Mean reported Monte Carlo share at n_draws = 1 over DRAWS design draws, per law and estimand."""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed

from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
from tests.studies.evidence.seeds import stream_seed

DRAWS = int(sys.argv[1]) if len(sys.argv) > 1 else 100


def one(law, r):
    warnings.simplefilter("ignore")
    frame = p.draw(law, s.CALIBRATION_N, stream_seed(p.STUDY, "design_mc_share", law, r))
    fit = s.fit("nice", law, frame, seed=r, n_draws=1, static_only=law != "G4")
    return dict(fit.simulation.monte_carlo_share)


if __name__ == "__main__":
    result = {}
    for law in p.MC_KEYS if hasattr(p, "MC_KEYS") else s.MC_KEYS:
        runs = Parallel(n_jobs=4)(delayed(one)(law, r) for r in range(DRAWS))
        result[law] = {k: float(np.mean([run[k] for run in runs])) for k in runs[0]}
        print(law, {k: round(v, 4) for k, v in result[law].items()}, flush=True)
    json.dump(result, open(Path(__file__).resolve().parent / "mc_share.json", "w"), indent=1)
