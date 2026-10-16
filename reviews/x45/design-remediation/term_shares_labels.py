"""Mean SE share of each D-term kind in every calibration label (contrasts included), 40 draws.

Run from the cleverly checkout: PYTHONPATH=. python term_shares_labels.py [draws]
Uses the design test's own ``label_shares`` so the pinned table and the recomputation agree.
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed

import tests.unit.test_parametric_gformula_design as d
from tests.studies import canonical_parametric_gformula as s
from tests.studies import parametric_gformula_properties as p
from tests.studies.evidence.seeds import stream_seed

DRAWS = int(sys.argv[1]) if len(sys.argv) > 1 else 40


def one(law, r):
    warnings.simplefilter("ignore")
    frame = p.draw(law, s.CALIBRATION_N, stream_seed(p.STUDY, "design_terms_labels", law, r))
    out = {}
    for label, blocks in d._label_blocks(law, frame, seed=r).items():
        out[label] = d._shares(blocks)
    return out


if __name__ == "__main__":
    result = {}
    for law in s.LAWS:
        runs = Parallel(n_jobs=4)(delayed(one)(law, r) for r in range(DRAWS))
        result.update(
            {
                label: {
                    k: round(float(np.mean([run[label][k] for run in runs])), 3)
                    for k in runs[0][label]
                }
                for label in runs[0]
            }
        )
        print(law, flush=True)
    json.dump(result, open(Path(__file__).resolve().parent / "term_shares_labels.json", "w"), indent=1)
    for label, kinds in result.items():
        print(label, kinds)
