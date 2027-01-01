"""How many shown intervals the finished build hides. usage: withheld.py DRAWS, from the merged build"""
import collections, sys, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
import numpy as np
import tests.studies.thin_node_supplement as D
from cleverly._inference_status import CONSTANT_NODE_STATUS
def one(a):
    c, i = a; cell = D.CELLS[c]; out = []
    try: rows = D.key_records(cell, D.draw(cell, np.random.default_rng(D.seed_of("x353-run", c, i))))
    except Exception as e: return [(c, 0, type(e).__name__, 0)]
    return [(c, r["horizon"], r["flagged"], r["status"] == CONSTANT_NODE_STATUS) for r in rows if r["arm"] == "rule"]
if __name__ == "__main__":
    n = int(sys.argv[1]); t = collections.Counter()
    with Pool(4) as p:
        for rows in p.imap_unordered(one, [(c, i) for c in D.CELLS for i in range(n)], chunksize=10):
            t.update(rows)
    print("cell visit | no event in a path and an interval before: shown, hidden | other: shown, hidden")
    for c in D.CELLS:
        for h in (1, 2, 3): print(c, h, "|", t[c, h, 1, False], t[c, h, 1, True], "|", t[c, h, 0, False], t[c, h, 0, True])
