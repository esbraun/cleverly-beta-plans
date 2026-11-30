"""Count fits whose estimated cumulative g reaches LTMLE's bound (plan section 5, review 6 m2).

Run from a cleverly-tmle checkout: PYTHONPATH=src python <this file>. Label 20271965: 100 draws,
each fitted with the declared and the squared_w1 learners. A fit reaches the bound when its support diagnostic reports a
truncated share above 0 at some node; the largest weight is reported too.
"""

import sys
import warnings
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, ".")
from tests.studies import _learned_regimen_k3_law as law  # noqa: E402


def one(i: int) -> tuple[int, int, int, float, float]:
    sample_seed, fold_seed = (int(x) for x in np.random.SeedSequence([20271965, i]).generate_state(2))
    frame = law.draw(law.DECLARED_N, sample_seed)
    hits, weights = [], []
    for pseudo in ("declared", "squared_w1"):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            support = law.fit(frame, pseudo, fold_seed).diagnostics.support().to_frame()
        hits.append(int((support["share_truncated"] > 0).any()))
        weights.append(float(support["max_weight"].max()))
    return i, hits[0], hits[1], weights[0], weights[1]


if __name__ == "__main__":
    with Pool(4) as pool:
        results = pool.map(one, range(100))
    print("truncating fits of 100: declared", sum(r[1] for r in results), "squared_w1", sum(r[2] for r in results))
    print("largest weight: declared", round(max(r[3] for r in results), 1), "squared_w1", round(max(r[4] for r in results), 1))
