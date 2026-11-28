"""Rev-3 diagnosis: per-row coverage and SE ratio of nulls_beside_signals at n = 4,000.

Fresh probe stream (``probe/rev3-coverage``), disjoint from the pilot, property and primary
streams. Run from a cleverly-tmle checkout of ``claude/x125-max-t``:
``python <this> OUT.csv CONFIG START STOP JOBS [N]`` (N defaults to 4,000; other n take
the stream ``probe/rev3-coverage/n<N>``).
"""
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import stats

from tests.studies import variable_importance as s
from tests.studies.evidence.seeds import stream_seed

LAW = "nulls_beside_signals"
N = 4_000


def one(args):
    config, r = args
    n = int(sys.argv[6]) if len(sys.argv) > 6 else N
    label = "probe/rev3-coverage" if n == N else f"probe/rev3-coverage/n{n}"
    seed = stream_seed(s.STUDY, label, LAW, config, r)
    frame, truth = s.draw_from_seed(f"{LAW}__{config}", n, seed)
    result = s.fit(frame, config)
    out = []
    for entry in result.entries:
        est = entry.estimate
        name = s.row_name(entry)
        lo, hi = (float(v) for v in est.ci)
        out.append(dict(config=config, r=r, row=name, truth=truth[name], estimate=float(est.psi),
                        se=float(est.std_error), lo=lo, hi=hi, p=float(est.pvalue),
                        padj=float(entry.adjusted_pvalue)))
    return out


if __name__ == "__main__":
    path, config, start, stop, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    with Pool(jobs) as pool:
        rows = [x for chunk in pool.imap_unordered(one, [(config, r) for r in range(start, stop)], chunksize=8) for x in chunk]
    pd.DataFrame(rows).to_csv(path, index=False)
