"""The gates of a study by the driver's own sampled rule, from a finished screen. Use: gates.py SCREEN.sqlite SLUG"""

import json
import sys
import warnings

warnings.filterwarnings("ignore")
from importlib import import_module
from multiprocessing import Pool

import streams
from reduce_gates import decide, samples
from sampled import Study

SLUG = sys.argv[2]


def read(n):
    import collections
    import sqlite3

    m, p = [import_module("tests.studies." + s) for s in streams.modules[SLUG]]
    study = Study(m, p)
    gates = [r for r in streams.gates() if r["study"] == SLUG]
    r = gates[n]
    if r["gate"] == "report":
        return None
    groups = collections.defaultdict(list)
    for i, d in sqlite3.connect(sys.argv[1]).execute("select id,data from draws"):
        d = json.loads(d)
        d["cells"] = json.loads(i)[3]
        names = {tuple(x) for x in d["cells"]} | {tuple(x) for x in d["outputs"]}
        for q in names:
            groups[(d["primary"], *q)].append(d)
    result = {"row": r}
    sources, loss = samples(study, r, groups, gates)
    state = decide(result, study.read(r, loss))
    return (
        r["family"],
        r["cell"],
        r["role"],
        [(s["screen"], s["flags"], s["loss"]) for s in sources],
        "before",
        result["baseline"],
        "misses",
        result["miss"],
        "left out",
        result["omit"],
        state,
    )


if __name__ == "__main__":
    n = sum(r["study"] == SLUG for r in streams.gates())
    with Pool(4) as pool:
        for x in pool.imap(read, range(n), chunksize=1):
            if x:
                print(*x, flush=True)
