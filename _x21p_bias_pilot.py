"""Python-only bias pilot: b = mean(estimate - truth) / SD(estimate) per cell, both forms."""
import sys, warnings
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor

def one(args):
    warnings.simplefilter("ignore")
    from tests.studies import canonical_adaptive_iptw_pairing as s
    scenario, rep = args
    key = (scenario, rep, s.STUDY.n_of(scenario))
    # stream offset so the pilot does not reuse the declared replicates' draws
    key2 = (scenario, rep + 100_000, key[2])
    _, _, rows = s._replicate(key2, s._draw(key2))
    return rows

if __name__ == "__main__":
    from tests.studies import canonical_adaptive_iptw_pairing as s
    reps = int(sys.argv[1])
    jobs = [(sc, r) for r in range(reps) for sc in s.SCENARIOS]
    out = []
    with ProcessPoolExecutor(4) as ex:
        for rows in ex.map(one, jobs, chunksize=8):
            out += rows
    df = pd.DataFrame(out)
    df.to_csv(sys.argv[2], index=False)
