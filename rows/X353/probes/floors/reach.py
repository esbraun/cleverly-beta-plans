"""reach.py SLUG SECONDS: how many fits of a registered study read a node where all followers hold one value.

The study's own primary and property loops run on their own seeds, first draws of every cell in turn, for SECONDS each."""
import os, sys, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import warnings; warnings.simplefilter("ignore")
import collections, importlib, inspect, json
import numpy as np
import cleverly.longitudinal.estimator as E
from tests.studies.evidence import replication as R
from tests.studies.evidence.registry import registered

CALLS, ship = [], E.boundary_loadings


def hook(levels, **kw):
    out = ship(levels, **kw)
    CALLS.append(0 if out is None else len(out.nodes))
    return out


class Stop(BaseException):
    pass


E.boundary_loadings = hook
slug, cap = sys.argv[1], float(sys.argv[2])
study = next(r for r in registered() if r.slug == slug)
out = dict(slug=slug, phases={})


def probe(plan, tasks, n_jobs, keep=None):
    cells = collections.OrderedDict()
    for t in tasks:
        cells.setdefault(t.cell, []).append(t)
    seen, start, depth = {}, time.time(), 0
    while time.time() - start < cap and any(len(c) > depth for c in cells.values()):
        for name, own in cells.items():
            if len(own) <= depth or time.time() - start > cap:
                continue
            CALLS.clear()
            try:
                R._fit(plan, own[depth])
                bad = 0
            except Exception:
                bad = 1
            s = seen.setdefault(name, [0, 0, 0, 0, len(own)])
            s[0] += 1; s[1] += bool(CALLS); s[2] += any(CALLS); s[3] += bad
        depth += 1
        if depth >= 3 and sum(s[0] for s in seen.values()) >= 12 and not any(s[1] for s in seen.values()):
            break  # no fit of this loop asks for the supplement
    out["phases"][plan.label] = dict(cells=len(cells), read=len(seen), tasks=sum(s[0] for s in seen.values()), ltmle=sum(s[1] for s in seen.values()),
                                     flagged=sum(s[2] for s in seen.values()), errors=sum(s[3] for s in seen.values()),
                                     flagged_cells={k: s for k, s in seen.items() if s[2]}, unread=[k for k in cells if k not in seen][:5])
    raise Stop


R._run = probe
R._PREFIX = 10**9  # hand over every draw at once
main, props = importlib.import_module(study.runner_module), importlib.import_module(study.properties_module)
try:
    main.draw_and_fit(replicates=study.replicates, n=study.n, n_jobs=1)
except Stop:
    pass
except BaseException as x:
    out["primary_error"] = f"{type(x).__name__}: {x}"[:200]
try:
    f = getattr(props, "generate_property_artifacts", None) or props.generate_property_rows
    f(n_jobs=1)
except Stop:
    pass
except BaseException as x:
    out["property_error"] = f"{type(x).__name__}: {x}"[:200]
print(json.dumps(out))
