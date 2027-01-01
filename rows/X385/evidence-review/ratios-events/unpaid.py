"""The registered draws whose bound the 1.3 line leaves unpaid, with the whole bound paid. Use: unpaid.py CELL [N]"""

import sys, os, warnings

warnings.filterwarnings("ignore")
R = "/tmp/w/x/plans/rows/X385/evidence/ratios"
sys.path.insert(0, R)
from multiprocessing import Pool

cell = sys.argv[1]
import cleverly.inference.influence as I
import ratios as Q
import numpy as np, pandas as pd


def one(j):
    I.HIDDEN_FLAG = 1.0
    stream = np.random.SeedSequence([Q.S.SEED, tuple(Q.S.READS).index(cell), j])
    r, n, t = Q.sample(cell, np.random.default_rng(stream.spawn(2)[0]))
    h, m, e = Q.check(r, n)
    return (
        j,
        m,
        int(e.supplies_inference),
        int(e.supplies_inference and e.ci[0] <= t <= e.ci[1]),
        e._hidden_factor,
    )


if __name__ == "__main__":
    a = pd.read_csv(f"{R}/{cell}.csv", header=None, skipinitialspace=True)
    ids = a.loc[a[2] == "unpaid", 0].tolist()
    if len(sys.argv) > 2:
        ids = ids[: int(sys.argv[2])]
    import tests.studies.policy_ratio_interval as S

    c = pd.read_parquet(
        "/tmp/w/x/tmle/tests/canonical/policy_ratio_interval/"
        + [
            f
            for f in os.listdir("/tmp/w/x/tmle/tests/canonical/policy_ratio_interval")
            if f.endswith("parquet")
        ][0]
    )
    with Pool(4) as p:
        o = pd.DataFrame(p.map(one, ids, chunksize=8))
    print(
        cell,
        len(o),
        o[1].value_counts().to_dict(),
        "shown",
        o[2].sum(),
        "covered",
        o[3].sum(),
        "factor",
        o[4].min(),
        o[4].max(),
    )
    print(c.columns.tolist()[:20])
