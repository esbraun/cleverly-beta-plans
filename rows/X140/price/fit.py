"""X140: fit the cost terms of the search from calibrate.py's timings, by the method of X169-F1.

  solve   seconds = c (n T)^a                    a whole position's solve and score, and a pass's start
  build   seconds = c (n T L)^a (1 + beta k2)    one candidate pair from the cached fits
  trial   seconds = c n^a h^b                    one trial, without its censoring predictions
  retain  seconds = c n^a h^b (1 + beta k)       the censoring predictions of a trial, k columns
  newton  seconds = c rows^a k^b                 one Newton fit, in two laws
The stacked censoring fits (newton_g2) have their own law.  The treatment fits (newton_g1) keep
the law of both kinds together: their own timings give one that runs 2.76 times its price at the
check cell, against 1.29.  Their spread and ratios are read on the treatment timings alone.
Least squares on log seconds, without the held-out cell (n 8,000, w 50) and the check cell r0_.
The held-out median ratio of measured to priced must lie within 1/1.5 and 1.5 for each term.  The
spread is the 5th and 95th percentile of measured over priced over the timings of the fit.

  python fit.py DIR
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

rows = []
for path in sorted(Path(sys.argv[1]).glob("*.jsonl")):
    for line in path.read_text().splitlines():
        r = json.loads(line)
        r["check"] = path.name.startswith("r0_")
        r["held"] = (r["n"], r["w"], r["T"]) == (8000, 50, 20)
        rows.append(r)
SIZE = {
    "solve": lambda r: (r["n"] * r["T"],),
    "build": lambda r: (r["cells"], r["k2"]),
    "trial": lambda r: (r["n"], r["h"]),
    "retain": lambda r: (r["n"], r["h"], r["nodes"] + r["k2"]),
    "newton_g1": lambda r: (r["rows"], r["k"]),
    "newton_g2": lambda r: (r["rows"], r["k"]),
}


def model(kind, theta, x):
    base = theta[0] + theta[1] * np.log(x[:, 0])
    if kind in ("build", "retain"):
        base = base + np.log1p(np.exp(theta[-1]) * x[:, -1])
    if kind in ("trial", "retain", "newton_g1", "newton_g2"):
        base = base + theta[2] * np.log(x[:, 1])
    return base


out = {}
for kind, size in SIZE.items():
    found = [r for r in rows if r["kind"].startswith(kind)]
    law = [r for r in rows if r["kind"].startswith("newton")] if kind == "newton_g1" else found
    law = [r for r in law if not r["held"] and not r["check"]]
    lx, ly = np.array([size(r) for r in law], float), np.log([r["s"] for r in law])
    use = [r for r in found if not r["held"] and not r["check"]]
    x, y = np.array([size(r) for r in use], float), np.log([r["s"] for r in use])
    start = [-15.0, 1.0] + [0.0] * (x.shape[1] - 1)
    theta = least_squares(lambda t: model(kind, t, lx) - ly, start).x
    ratio = np.exp(y - model(kind, theta, x))
    constants = [np.exp(theta[0]), *theta[1:]]
    if kind in ("build", "retain"):
        constants[-1] = np.exp(theta[-1])
    entry = {"constants": [float(f"{v:.4g}") for v in constants],
             "spread": [round(float(np.percentile(ratio, q)), 2) for q in (5, 95)], "timings": len(use)}
    for name in ("held", "check"):
        group = [r for r in found if r[name]]
        if group:
            gx = np.array([size(r) for r in group], float)
            entry[name] = round(float(np.median(np.array([r["s"] for r in group]) / np.exp(model(kind, theta, gx)))), 2)
    out[kind] = entry
out["fallback trials"] = sum(r["kind"] == "fallback" for r in rows)
print(json.dumps(out, indent=1))
