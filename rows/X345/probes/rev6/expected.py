"""Expected number of draws with a constant level or arm, per fit set of a registered study.

usage: expected.py ARTIFACT_KEY...    (cwd: a cleverly-tmle checkout; PYTHONPATH as in README)

The study's own loops hand over their keys, draw and fit; a few keys of each fit set are fitted
with a recorder in the estimate builder, and nothing is written.  For a level of m rows whose
outcome has the frequencies p_v, the chance of one value is sum(p_v**m); the outcome's frequencies
are read on the level's rows, pooled over the fitted keys.
"""

import collections
import itertools
import json
import sys
import time
import warnings

import cleverly.longitudinal.estimator as E
import level_rule as L
import numpy as np
from tests.studies.evidence import replication
from tests.studies.evidence.registry import registered

warnings.filterwarnings("ignore")
KEYS = 3
CAP = 45.0  # seconds a study may take
NOW = []


class Stop(Exception):
    pass


old = E._judge_unseen_means


def judge(data, estimates, contributors, support_of, scaler):
    for fits in contributors.values():
        if len(fits) != 1:
            continue
        fit = fits[0]
        if fit.hazard_clever is not None or data.treatment.shape[1] < fit.horizon:
            continue
        rows, a, eta, y, _, _ = L.read(data, fit)
        levels = np.unique(a[rows])
        if levels.size > 12:
            continue
        for level in levels:
            at = rows & (a == level)
            values, counts = np.unique(np.round(y[at], 10), return_counts=True)
            NOW.append(
                (fit.regimen.label, fit.horizon, float(level), levels.size,
                 int(at.sum()), dict(zip(values.tolist(), counts.tolist())),
                 float(np.sum(eta[at] ** 2) / np.sum(eta[rows] ** 2)))
            )
    return old(data, estimates, contributors, support_of, scaler)


E._judge_unseen_means = judge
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
            done = 0
            for key in own[:KEYS]:
                if time.time() - start > CAP and done:
                    break
                NOW.clear()
                try:
                    fit_one(key, None if draw is None else draw(key))
                except Exception as err:
                    notes.append(tag + " " + repr(err)[:80])
                    break
                done += 1
                for lab, t, lev, k, m, freq, c2 in {tuple(map(str, x)): x for x in NOW}.values():
                    cells[lab, t, lev, k > 1].append((m, freq, c2))
            worst = []
            for cell, seen in cells.items():
                total = collections.Counter()
                for _, freq, _ in seen:
                    total.update(freq)
                p = np.array(list(total.values()), float)
                if p.size == 1:  # one value so far: the rate the counts do not rule out
                    p = np.array([p[0], 1.0])
                p /= p.sum()
                chance = float(np.mean([np.sum(p**m) for m, _, _ in seen]))
                worst.append((chance * len(own), cell, round(np.mean([s[0] for s in seen])),
                              round(1 - p.max(), 4), round(np.mean([s[2] for s in seen]), 3)))
            worst.sort(key=lambda x: -x[0])
            mixed = [w for w in worst if w[1][3]]
            whole = [w for w in worst if not w[1][3]]
            print(json.dumps([name, label, tag, len(own), done,
                              [(round(w[0], 5), *w[1:]) for w in mixed[:2]],
                              [(round(w[0], 5), *w[1:]) for w in whole[:1]]], default=str), flush=True)
    print(json.dumps([name, "END", str(r.publication_policy), notes, round(time.time() - start)]), flush=True)
