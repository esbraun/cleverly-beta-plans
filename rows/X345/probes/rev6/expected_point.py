"""Expected number of draws with a constant arm or arm-by-column cell, per fit set, point studies.

usage: expected_point.py ARTIFACT_KEY...    (cwd: a cleverly-tmle checkout; PYTHONPATH as in README)

Like expected.py, but it draws and fits nothing: 30 draws of each fit set, each arm alone and
crossed with each column of 2 to 4 values.  The crossed cells are a superset of the strata,
modifier cells and fixed levels that an estimate can read.
"""

import collections
import json
import sys
import time
import warnings

import numpy as np
from tests.studies.evidence import replication
from tests.studies.evidence.registry import registered

warnings.filterwarnings("ignore")
KEYS = 30


class Stop(Exception):
    pass


GOT = []


def take(keys, fit_one, *args, draw=None, cell_of=None, label="primary", **kw):
    GOT.append((label, list(keys), fit_one, draw))
    if label == "primary":
        raise Stop
    return []  # a study with several property loops goes on to the next one


for name in ("fit_primary", "fit_properties", "fit_replicates"):
    orig = getattr(replication, name)
    setattr(replication, name, take)
    orig._x = name


def patch():
    for mod in list(sys.modules.values()):
        for name in ("fit_primary", "fit_properties", "fit_replicates"):
            got = getattr(mod, name, None)
            if callable(got) and getattr(got, "_x", None):
                setattr(mod, name, take)


def group(key):
    flat = []

    def walk(x):
        if isinstance(x, (tuple, list)):
            for v in x:
                walk(v)
        elif isinstance(x, str):
            flat.append(x)

    walk(key)
    return "/".join(flat)[:90]


table = {r.artifacts.name: r for r in registered()}
for name in sys.argv[1:]:
    r = table[name]
    GOT.clear()
    notes = []
    run = r.runner()
    calls = [lambda: run.draw_and_fit(replicates=r.replicates, n=r.n, n_jobs=1)]
    try:
        from importlib import import_module

        props = import_module(r.properties_module)
        calls.append(lambda: props.generate_property_rows(n_jobs=1))
    except Exception as err:
        notes.append(repr(err)[:80])
    patch()
    for call in calls:
        try:
            call()
        except Stop:
            pass
        except Exception as err:
            notes.append(repr(err)[:120])
    start = time.time()
    for label, keys, fit_one, draw in GOT:
        sets = collections.OrderedDict()
        for key in keys:
            sets.setdefault(group(key), []).append(key)
        for tag, own in sets.items():
            cells = collections.defaultdict(list)
            if draw is None:
                notes.append(tag + " no draw")
                continue
            for key in own[:KEYS]:
                try:
                    got = draw(key)
                    frame = next(
                        x for x in (got if isinstance(got, tuple) else (got,)) if hasattr(x, "columns")
                    )
                    c = {str(k).lower(): np.asarray(frame[k], dtype=float) for k in frame.columns
                         if str(k).lower() != "fold"}
                    a, y = c["a"], c["y"]
                except Exception as err:
                    notes.append(tag + " " + repr(err)[:70])
                    break
                ok = np.isfinite(a) & np.isfinite(y)
                if np.unique(a[ok]).size > 8:
                    break
                for level in np.unique(a[ok]):
                    at = ok & (a == level)
                    cells["arm", level].append(np.unique(y[at], return_counts=True))
                    for col, v in c.items():
                        if col in "ay" or not 2 <= np.unique(v[ok]).size <= 4:
                            continue
                        for x in np.unique(v[ok & np.isfinite(v)]):
                            cells["arm x " + col, level, x].append(
                                np.unique(y[at & (v == x)], return_counts=True)
                            )
            worst = {}
            for cell, seen in cells.items():
                total = collections.Counter()
                for v, k in seen:
                    total.update(dict(zip(v.tolist(), k.tolist())))
                p = np.array(list(total.values()), float)
                p = np.array([p[0], 1.0]) if p.size == 1 else p
                p /= max(p.sum(), 1.0)
                sizes = [int(k.sum()) for _, k in seen]
                chance = float(np.mean([np.sum(p**m) if m > 1 else m for m in sizes]))
                kind = "arm" if cell[0] == "arm" else "crossed"
                row = (float(f"{chance * len(own):.3g}"), cell, min(sizes), round(float(p.max()), 4))
                if kind not in worst or row[0] > worst[kind][0]:
                    worst[kind] = row
            print(json.dumps([name, label, tag, len(own), worst], default=str), flush=True)
    print(json.dumps([name, "END", str(r.publication_policy), notes[:4], round(time.time() - start)]), flush=True)
