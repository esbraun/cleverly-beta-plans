"""share.py SLUG DRAWS PATTERN: the flagged share of each property cell of a registered study, from its own first draws, and
the ratio of the mean standard error with the new bound over the mean with the shipped one, in the worst estimate of the cell."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import collections, dataclasses, importlib, re, warnings
import numpy as np
from joblib import Parallel, delayed
import cleverly.longitudinal.estimator as E
from tests.studies.evidence import replication as R
from tests.studies.evidence.registry import registered

ship, slug, draws, pattern = E.boundary_loadings, sys.argv[1], int(sys.argv[2]), sys.argv[3]


KEEP, fit = [], E._SequentialEstimator.fit


def record(self, *a, **k):
    KEEP.append(fit(self, *a, **k))
    return KEEP[-1]


class Stop(BaseException):
    pass


def rows(plan, task, old):
    hit = []

    def hook(levels, **kw):
        out = ship(levels, **kw)
        hit.append(out is not None and bool(len(out.nodes)))
        return dataclasses.replace(out, loadings=out.decision) if old and out is not None else out

    seen, E.boundary_loadings, E._SequentialEstimator.fit = {}, hook, record
    KEEP.clear()
    R._fit(plan, task)
    for i, result in enumerate(KEEP):
        for name, x in result.estimates.items():
            seen[i, name] = float(x.plugin_std_error if x.plugin_std_error is not None else np.nan)
    return seen, any(hit)


def one(plan, task):
    warnings.simplefilter("ignore")
    try:
        new, flag = rows(plan, task, False)
        return task.cell, new, rows(plan, task, True)[0] if flag else None
    except Exception as error:
        return task.cell, repr(error)[:80], "error"


def run(plan, tasks, n_jobs, keep=None):
    taken, own = collections.Counter(), []
    for t in tasks:
        if re.search(pattern, str(t.cell)) and taken[t.cell] < draws:
            taken[t.cell] += 1
            own.append(t)
    print(len(taken), "cells,", len(own), "draws", flush=True)
    show(Parallel(4)(delayed(one)(plan, t) for t in own))
    raise Stop


def show(out):
    share, total = collections.Counter(), collections.Counter()
    sums = collections.defaultdict(lambda: [0.0, 0.0])
    for cell, new, old in out:
        total[cell] += 1
        if isinstance(new, str):
            print(cell, new); continue
        share[cell] += old is not None
        was = new if old is None else old
        for name, a in new.items():
            if np.isfinite(a) and np.isfinite(was[name]):
                sums[cell, name][0] += a; sums[cell, name][1] += was[name]
    for cell in sorted(share, key=str):
        worst = max((v[0] / v[1], k[1]) for k, v in sums.items() if k[0] == cell and v[1])
        if share[cell]:
            print(cell, "flagged", share[cell], "of", total[cell], "largest ratio of mean SE", round(worst[0], 4), worst[1])
    print("cells without a flagged fit:", sum(share[c] == 0 for c in total), "of", len(total))


R._run = run
R._PREFIX = 10**9
study = next(r for r in registered() if r.slug == slug)
props = importlib.import_module(study.properties_module)
f = getattr(props, "generate_property_artifacts", None) or props.generate_property_rows
try:
    f(n_jobs=1)
except Stop:
    pass
