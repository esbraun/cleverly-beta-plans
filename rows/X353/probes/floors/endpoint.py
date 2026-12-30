"""Section 5a: does the new bound move any end-of-study estimate?

    PYTHONPATH=. python endpoint.py DRAWS [end | survival | competing]

On an end-of-study outcome a node is flagged only when every follower of the last node holds one value. Every node before it
then reads that same value, so the estimate is 0 or 1 and its interval is withheld. The probe fits the study's designs with
all their plans and reads, for each estimate, whether the added variance differs from the shipped one."""
import collections, sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from joblib import Parallel, delayed
from splice import S, frame_of, law

from cleverly._inference_status import STATUS_RECORDS

draws, only = int(sys.argv[1]), sys.argv[2:]


def shown(status):
    return status not in STATUS_RECORDS or STATUS_RECORDS[status].interval == "shown"


def read(name, sizes, clusters, draw, family, mechanism):
    warnings.simplefilter("ignore")
    d, out = law.DESIGNS_BY_NAME[name], collections.Counter()
    try:
        result, _ = S.fit_draw(d, frame_of((name, sizes, clusters), draw), clusters, family, mechanism)
    except Exception:
        return (d.outcome, name), collections.Counter(refused=1)
    out["fits"] += 1
    for x in result.estimates.values():
        out["estimates"] += 1
        if x.node is None:
            continue
        moved = x.node.node_variance != x.node.decision_variance
        out["with a flagged node"] += 1
        out["moved"] += moved
        out["moved and shown"] += moved and shown(x.inference)
    return (d.outcome, name), out


total = collections.defaultdict(collections.Counter)
jobs = [(n, s, j, r, f, m) for n, d in law.DESIGNS_BY_NAME.items() if not only or d.outcome in only for s in ("equal40", "unequal40") for j in (6, 8, 12, 20)
        for f in ("ltmle_in_sample", "ltmle_cross_fitted") for m in ("estimated",) for r in range(draws)]
for (outcome, name), c in Parallel(4)(delayed(read)(*x) for x in jobs):
    total[outcome].update(c)
for k, v in total.items():
    print(k, dict(v))
