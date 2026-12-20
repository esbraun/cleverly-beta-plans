"""Excluded E width and site pilot. No production entry point or performance readout."""
import json
import math
import os
import re
import resource
import sys
import time
import warnings

STARTUP = time.monotonic()

import numpy as np
import pandas as pd
from scipy.stats import binom
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression, Ridge

from cleverly.estimators import TMLE
from cleverly.inference.cluster import effective_clusters


PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
BLOCK = (140, 70) + (30,)*5 + (31,)*6
WIDTH = {"w25": (500, 25, 1), "w125": (500, 125, 1), "w250": (500, 250, 1),
         "strong": (500, 250, 50), "larger": (1000, 250, 1)}
CASES = (*WIDTH, "sites13", "flat", "sites26")
FIXTURES = ("arm159", "arm160", "inside", "ratio", "below", "absent", "largeonly")
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "POLARS_MAX_THREADS")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def emit(event, **data):
    print(json.dumps(dict(event=event, **data), sort_keys=True, allow_nan=False), flush=True)


def seed_prefix(cell, stage, i):
    fixture = cell in FIXTURES
    require(stage in (0, 1, 2) and (not fixture or stage == 0), "stage")
    require(cell in CASES or fixture, "cell")
    wide = cell in WIDTH or cell.startswith("arm")
    block = (4 if cell.startswith("arm") else 5) if fixture else (
        1 if cell == "larger" else 0 if wide else 3 if cell == "sites26" else 2)
    return [20261219, 505, stage, block, i]


def generate(cell, stage, i):
    """Shared draws within each matched block. Stage zero fixtures only."""
    fixture = cell in FIXTURES
    wide = cell in WIDTH or cell.startswith("arm")
    seed = seed_prefix(cell, stage, i)
    rng = np.random.default_rng(np.random.SeedSequence(seed+[0]))
    fit_seed = int(np.random.SeedSequence(seed+[1]).generate_state(1)[0])
    if wide:
        n, p, c = WIDTH.get(cell, WIDTH["w25"])
        x = rng.normal(size=(n, 250))[:, :p]*(25/(25+np.arange(p)))
        a = rng.binomial(1, .5, n)
        if fixture:
            a = (rng.permutation(n) < int(cell[3:])).astype(int)
        y = x[:, 0] + .25*a + rng.normal(size=n)
        q = Ridge(alpha=c*(n/500)**.75)
        g = DummyClassifier(strategy="prior")
        sites = types = None
    else:
        sizes = BLOCK * (2 if cell == "sites26" else 1)
        if cell == "ratio":
            sizes = (141, 69) + (30,)*5 + (31,)*6
        if cell == "below":
            sizes = (140, 74) + (30,)*9 + (31,)*2
        n = sum(sizes)
        sites = np.repeat(np.arange(len(sizes)), sizes)
        types = rng.binomial(1, .10, len(sizes))
        x = rng.normal(size=(n, 1))
        a = rng.binomial(1, .5, n)
        if fixture:
            # Preserve marginal arm support. Do not activate the arm-heterogeneity gate.
            a = np.arange(n) % 2
            types[:] = 0
            if cell != "absent":
                types[0 if cell == "largeonly" else 1] = 1
        response = .06 if cell == "flat" else .60*types[sites]
        y = (rng.random(n) < .10+a*response).astype(int)
        q = LogisticRegression(max_iter=1000, tol=1e-10)
        g = LogisticRegression(max_iter=1000, tol=1e-10)
    frame = pd.DataFrame(x, columns=[f"W{k+1}" for k in range(x.shape[1])])
    names = list(frame.columns)
    frame["A"], frame["Y"] = a, y
    if sites is not None:
        frame["site"] = sites
    return frame, names, q, g, fit_seed, sites, types, seed


def solve(draw):
    frame, names, q, g, fit_seed, sites, _, _ = draw
    return TMLE(outcome_learner=q, treatment_learner=g, estimands=("ate",), reference=0,
                random_state=fit_seed, simultaneous=False, cross_fit=False, n_jobs=1).fit(
        frame, outcome="Y", treatment="A", covariates=names,
        id="site" if sites is not None else None).single()


def inspect_draw(draw, result, data=None):
    if data is None:
        data = {}
    frame, names, _, _, _, sites, _, _ = draw
    a, y = frame["A"].to_numpy(), frame["Y"].to_numpy()
    data.update(n=len(y), p=len(names))
    e = result["ate"]
    data.update(label=e.support.label, row=e.support.row, inference=e.inference,
                reason=e.support.reason, limits=e.support.limits,
                supplies_inference=bool(e.supplies_inference), issued=False)
    require(data["supplies_inference"], "withheld")
    lo, hi = e.ci
    require(np.isfinite([lo, hi, e.psi, e.std_error]).all() and lo <= e.psi <= hi
            and e.std_error > 0, "invalid interval")
    data["issued"] = True
    fl = result.fluctuations["mean"]
    data.update(converged=bool(fl.converged), target=fl.method)
    require(fl.converged, "targeting did not converge")
    prop = result.nuisance.bounded_propensity(result.config.g_bounds)
    # The solver uses its [0,1] scale. Undo the default 10% padding for the public contrast.
    lower, span = (float(y.min()-.1*np.ptp(y)), float(1.2*np.ptp(y))) if sites is None else (0., 1.)
    require(abs(result.nuisance.scaler.lower-lower) < 1e-10 and
            abs(result.nuisance.scaler.range-span) < 1e-10, "outcome scale")
    values, curves, scores, counts = [], [], [], []
    for level in (0, 1):
        g = prop[:, result.nuisance.propensity.column_for(float(level))]
        mask = a == level
        h = mask/g
        if sites is None:
            require(np.max(np.abs(g-mask.mean())) < 1e-10, "empirical propensity")
        q = lower + span*fl.targeted.arms[float(level)]
        term = h*(y-q)
        scores.append(abs(term.mean())/(span*h.mean()))
        counts.append(np.sum(h*h)**2 / np.sum(h**4))
        values.append(q.mean())
        curves.append(term + q-q.mean())
    require(max(scores) <= 1.1e-10, "relative arm score")
    require(abs(values[1]-values[0]-e.psi) < 1e-9, "targeted plug-in")
    require(np.max(np.abs(curves[1]-curves[0]-e.influence_curve)) < 1e-8, "ATE curve")
    require(np.max(np.abs(2*curves[0])) > 1e-3, "wrong contrast invisible")
    require(abs(e.leverage.label_count-min(counts)) < 1e-7, "wrong arm support")
    data.update(arm_count=float(min(counts)), correction=float(e.leverage.multiplier),
                initial_nonzero=bool(np.max(np.abs(fl.score_initial)) > 1e-9),
                score_ok=True, curve_ok=True, control_ok=True)
    if sites is not None:
        sizes = np.bincount(sites)
        eff = effective_clusters(sites, arms=[a == 0, a == 1])
        data.update(groups=len(sizes), imbalance=float(max(sizes)/sizes.mean()),
                    kish=float(len(sites)**2 / np.sum(sizes**2)),
                    effective=float(eff.effective), inflation=float(eff.inflation))
        require(e.reference_df is not None, "missing t reference")
    return data


def check_disposition(cell, draw, data):
    if cell == "arm159":
        require(data["label"] == "experimental" and data["inference"] == "sparse_arm_plugin"
                and abs(data["arm_count"]-159) < 1e-7, "below arm floor")
    elif cell == "ratio":
        require(data["label"] == "experimental" and data["imbalance"] > 3.34
                and data["effective"] >= 8.5 and data["inference"] == "influence_curve",
                "above imbalance cap")
    elif cell == "below":
        require(data["label"] == "experimental" and data["inference"] == "few_cluster_plugin"
                and data["effective"] < 8.5 and data["imbalance"] < 3.34, "below K floor")
    elif cell in FIXTURES or data["label"] == "supported":
        expected = "T01.continuous" if draw[5] is None else "T11.in_sample"
        require(data["label"] == "supported" and data["row"] == expected
                and data["inference"] == "influence_curve", "label or status")
        if cell == "arm160":
            require(abs(data["arm_count"]-160) < 1e-7, "arm floor")


def pilot(cell, i):
    start = time.monotonic()
    seed = seed_prefix(cell, 0, i)
    data = dict(cell=cell, index=i, seed=seed, data_seed=seed+[0], fit_seed=None,
                label=None, row=None, reason=None, limits=None, inference=None,
                supplies_inference=None, issued=None)
    phase = "generate"
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter("always")
        try:
            data["fit_seed"] = int(np.random.SeedSequence(seed+[1]).generate_state(1)[0])
            draw = generate(cell, 0, i)
            require(draw[4] == data["fit_seed"] and draw[-1] == seed, "seed mismatch")
            phase = "fit"
            result = solve(draw)
            phase = "inspect"
            inspect_draw(draw, result, data)
            phase = "disposition"
            require(all(w.category.__name__ != "ConvergenceWarning" for w in log),
                    "learner convergence")
            check_disposition(cell, draw, data)
            require(all(math.isfinite(x) for x in data.values() if isinstance(x, float)),
                    "nonfinite diagnostic")
            data["failure"] = None
        except Exception as exc:
            data["failure"] = dict(phase=phase, category=type(exc).__name__, message=str(exc))
            for key, value in data.items():
                if isinstance(value, float) and not math.isfinite(value):
                    data[key] = str(value)
            raise
        finally:
            data.update(seconds=time.monotonic()-start, warnings=[
                dict(category=w.category.__name__, message=str(w.message)) for w in log])
            emit("attempt", **data)
    return data


def main():
    require(len(sys.argv) == 3 and sys.argv[1] == "pilot" and
            re.fullmatch("[0-9a-f]{40}", sys.argv[2]), "pilot REV only")
    require(all(os.environ[k] == "1" for k in THREADS), "thread setting")
    emit("start", revision=sys.argv[2], pin=PIN, stage=0, seconds=time.monotonic()-STARTUP)
    # Deterministic design power. Do not compute any pilot outcomes against truth.
    for m, cutoff in ((4000, 3755), (5000, 4700)):
        require(binom.cdf(cutoff, m, .95) < .001 <= binom.cdf(cutoff+1, m, .95),
                "critical value")
        power = float(binom.cdf(cutoff, m, .93))
        require(power > .98, "power")
        emit("design", m=m, cutoff=cutoff, power93=power)
    for cell in CASES:
        rows = [pilot(cell, i) for i in range(8)]
        require(sum(r["label"] == "supported" for r in rows) >= 7, f"{cell} feasibility")
        require(any(r["initial_nonzero"] for r in rows), f"{cell} targeting control invisible")
    for cell in FIXTURES:
        pilot(cell, 0)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    require(peak < 2*1024**2, "pilot memory")
    emit("complete", attempts=8*len(CASES)+len(FIXTURES), peak_kib=peak)


if __name__ == "__main__":
    main()
