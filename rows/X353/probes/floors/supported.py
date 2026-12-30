"""Section 5a: which entries below 40 can carry a supported label.

    PYTHONPATH=. python supported.py        in the root of cleverly-tmle

A label below 40 clusters needs a registered row whose fewest clusters are below 40. The first part lists every such row.
The second fits the study's own designs, with 20 and 39 clusters of equal size, and lists each entry under which an estimate
reads `supported`. The stochastic plans stay out of the fit, because a plan of a kind that no row covers takes the label
from every estimate of its fit."""
import collections, sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from joblib import Parallel, delayed
from splice import S, STATIC, frame_of, law, shipped
from cleverly._support_rows import CLUSTER_COUNTS

FAMILIES = ("ltmle_in_sample", "ltmle_cross_fitted")


def read(family, name, clusters, draw):
    warnings.simplefilter("ignore")
    d, out = law.DESIGNS_BY_NAME[name], []
    for drop in ({"stochastic"}, {g.kind for g in law.regimens(d)} - set(STATIC)):
        names = tuple(g.name for g in law.regimens(d) if g.kind in drop)
        try:
            result, _ = S.fit_draw(d, frame_of((name, "equal40", clusters), draw), clusters, family, "estimated", exclude=names)
        except Exception as error:
            out.append((family, name, "refused", type(error).__name__, clusters))
            continue
        for e in S.estimands(name):
            x = result.estimates.get(e.name)
            if x is not None:
                out.append((family, name, e.kind, x.support.label, clusters))
    return out


print("rows below 40 clusters:", {k: v for k, v in CLUSTER_COUNTS.items() if v < 40})
f = shipped()
entry = {(r.family, r.design, r.kind): int(r.ship) for r in f.itertuples() if r.ship < 40}
jobs = [(a, n, j, r) for a in FAMILIES for n in sorted({k[1] for k in entry}) for j in (20, 39) for r in range(3)]
seen = collections.defaultdict(collections.Counter)
for part in Parallel(4)(delayed(read)(*job) for job in jobs):
    for family, name, kind, label, clusters in part:
        if clusters >= entry.get((family, name, kind), 99) or kind == "refused":
            seen[family, name, kind][label] += 1
print(len(entry), "entries below 40;", sum(k in entry for k in seen), "read here")
for k, v in sorted(seen.items()):
    if v["supported"] or k not in entry:
        print(*k, "entry", entry.get(k), dict(v))

from cleverly._inference_status import LONGITUDINAL_ESTIMAND_FLOORS as TABLE
from tests.studies import few_cluster_longitudinal_msm as M

model = {k: v for k, v in TABLE.items() if k[2].startswith("msm_") and v < 40}
print(len(model), "model entries below 40,", sum(k[1].levels == "continuous" for k in model), "of them on a continuous design")


def coefficients(fit, name, clusters, draw):
    warnings.simplefilter("ignore")
    try:
        result = M.fit_draw(fit, M.law.DESIGNS_BY_NAME[name], clusters, frame_of((name, "equal40", clusters), draw))
    except Exception as error:
        return [(M.family_of(fit), name, "refused " + repr(error)[:90])]
    return [(M.family_of(fit), name, x.support.label) for x in result.estimates.values()]


jobs = [(a, n, j, r) for a in M.FITS for n in M.DESIGNS for j in (20, 39) for r in range(1)]
seen = collections.Counter(x for part in Parallel(4)(delayed(coefficients)(*job) for job in jobs) for x in part)
labels = collections.Counter()
for (_, _, label), n in seen.items():
    labels[label] += n
print("coefficients:", dict(labels))
