"""What the open gates of learned-rule-fold-covariance read at the flag rate of the screen.
Losses: the flagged screen draws, plus the same share of the draws not screened, chosen at random.
'hidden now' leaves out the draws that the older check hides on main as well."""

import collections
import json
import sqlite3
import sys
import warnings

warnings.filterwarnings("ignore")
from importlib import import_module
from multiprocessing import Pool

import numpy as np
import streams
from reduce_gates import primary
from sampled import Study

SLUG = "learned-rule-fold-covariance"


def read(n):
    m, p = [import_module("tests.studies." + s) for s in streams.modules[SLUG]]
    st = Study(m, p)
    gates = [r for r in streams.gates() if r["study"] == SLUG]
    r = gates[n]
    if r["gate"] == "report":
        return
    g = collections.defaultdict(list)
    for i, d in sqlite3.connect(sys.argv[1]).execute("select id,data from draws"):
        d = json.loads(d)
        for q in {tuple(x) for x in json.loads(i)[3]} | {
            tuple(x) for x in d["outputs"]
        }:
            g[(d["primary"], *q)].append(d)
    ph = primary(st.record, r)
    out = []
    N = int(r["draws"])
    deps = st.dependencies(r)
    for seed in range(5):
        rng = np.random.default_rng([385, seed])
        loss = {}
        memo = {}
        for q in deps:
            ds = g[(ph, *q)]
            ids = {d["index"] for d in ds if d["flag"]}
            key = tuple(sorted(ids))
            if key not in memo:
                rate = len(ids) / len(ds)
                memo[key] = ids | (
                    {
                        *(
                            400 + np.flatnonzero(rng.random(max(N, 400) - 400) < rate)
                        ).tolist()
                    }
                )
            loss[q] = memo[key]
        out.append(tuple(st.read(r, loss, True)[1:]))
    c = collections.Counter(out)
    nf = {q: sum(d["flag"] for d in g[(ph, *q)]) for q in deps}
    return (
        r["family"],
        r["cell"],
        r["role"],
        N,
        sorted(set(nf.values())),
        "(as misses, left out):",
        dict(c),
    )


if __name__ == "__main__":
    n = sum(r["study"] == SLUG for r in streams.gates())
    with Pool(4) as po:
        for x in po.imap(read, range(n), chunksize=1):
            if x:
                print(*x, flush=True)
