"""Compare exact public results with a second checkout by comparing stdout."""

from pathlib import Path
import sys
import warnings

probes = Path(__file__).resolve().parents[2] / "probes"
sys.path.insert(0, str(probes))
import base
from screen import sample
from cleverly.estimators.serialize import dumps, loads
import numpy as np


def record(f, alerts):
    print(f.inference_status, f.extra["adaptive_iptw"].stop, alerts)
    restored = loads(dumps(f))
    for name, e in f.estimates.items():
        print(name, e.support.label, e.inference, float(e.psi).hex())
        assert e.psi == restored.estimates[name].psi
        if e.supplies_inference:
            print([float(x).hex() for x in (e.std_error, *e.ci)])


data, _, p = sample("600-0.5-d", 7422937900001)
for known in (True, False):
    for form in ("targeted", "one_step"):
        for c in (0, 7):
            print(known, form, c)
            record(*base.fit(data.assign(Y=data.Y + c), p, known, form=form))

d, _, p = sample("600-0.5-d", 7422937902001)
for kind in ["reverse", "zero", "repeat", "cluster", "constant", "scale"]:
    values = []
    for change in (False, True):
        x = d.copy()
        ix = np.arange(len(x))
        cfg = dict(random_state=74229379, estimands=["ate"], max_iter=1000)
        kw = {}
        if kind == "reverse" and change:
            ix = ix[::-1]
        if kind == "zero":
            if change:
                x["wt"] = (ix >= 30).astype(float)
                kw.update(weights="wt", mechanism_law="target")
            else:
                ix = ix[30:]
        if kind == "repeat":
            cfg.update(cross_fit=True, n_folds=3, repeats=3)
        if kind == "cluster":
            x["cl"] = ix // 2
            kw.update(id="cl")
        if kind == "constant":
            x.loc[x.A == 1, "Y"] = 1.0
        if change and kind in ("repeat", "cluster", "constant"):
            x.Y += 7
        if change and kind == "scale":
            x.Y *= 4
        with warnings.catch_warnings(record=True) as alerts:
            warnings.simplefilter("always")
            f = (
                base._iptw(**cfg)
                .fit(
                    x.iloc[ix].reset_index(drop=True),
                    outcome="Y",
                    treatment="A",
                    covariates=["W1", "W2"],
                    treatment_probabilities=np.c_[1 - p, p][ix],
                    **kw,
                )
                .single()
            )
        print(kind, change)
        record(f, [(a.category.__name__, str(a.message)) for a in alerts])
        e = f.estimates["ate"]
        assert loads(dumps(f)).estimates["ate"].psi == e.psi
        values.append(e.psi / (4 if change and kind == "scale" else 1))
    print(kind, values[1] - values[0], e.inference, flush=True)
