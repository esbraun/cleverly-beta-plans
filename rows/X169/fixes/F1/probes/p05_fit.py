"""X169-F1 p05: fit the selection's three cost terms from p05_calibrate.py's timings.

  solve  seconds = c_s * (n T)^a_s                      (one targeting solve and its score)
  build  seconds = c_b * (n T L)^a_b * (1 + beta k2)    (one candidate pair from cached fits)
  newton seconds = c_n * rows^a_n * k^b_n               (one Newton fit; g1 and g2 together)

Each term is fit by least squares on log seconds over the calibration cells, leaving out the
held-out cell (n 8,000, w 50), which it then predicts: the median ratio of measured to
predicted there must lie within 1/1.5 and 1.5 per term.  The SPREAD of each term is the 5th
and 95th percentiles of measured over predicted over every timing used in the fit.  Cells
whose file name starts with r0_ are checks only, never fitted.

  python p05_fit.py DIR [DIR ...]
"""
import glob, json, sys
import numpy as np
from scipy.optimize import least_squares

rows = []
for d in sys.argv[1:]:
    for f in sorted(glob.glob(f"{d}/*.jsonl")):
        for line in open(f):
            r = json.loads(line)
            r["check"] = f.split("/")[-1].startswith("r0_")
            r["held"] = (r["n"], r["w"], r["T"]) == (8000, 50, 20)
            rows.append(r)


def design(kind, r):
    if kind == "solve":
        return (r["n"] * r["T"],)
    if kind == "build":
        return (r["cells"], r["k2"])
    return (r["rows"], r["k"])


def model(kind, theta, x):
    if kind == "solve":
        return theta[0] + theta[1] * np.log(x[:, 0])
    if kind == "build":
        return theta[0] + theta[1] * np.log(x[:, 0]) + np.log1p(np.exp(theta[2]) * x[:, 1])
    return theta[0] + theta[1] * np.log(x[:, 0]) + theta[2] * np.log(x[:, 1])


out = {}
for kind, members in (("solve", ("solve",)), ("build", ("build",)),
                      ("newton", ("newton_g1", "newton_g2"))):
    sel = [r for r in rows if r["kind"] in members]
    fit = [r for r in sel if not r["held"] and not r["check"]]
    x = np.array([design(kind, r) for r in fit], dtype=float)
    y = np.log([r["s"] for r in fit])
    start = np.array([-15.0, 1.0] + ([0.0] if kind != "solve" else []))
    res = least_squares(lambda t: model(kind, t, x) - y, start)
    theta = res.x
    ratio = np.exp(y - model(kind, theta, x))
    spread = (float(np.percentile(ratio, 5)), float(np.percentile(ratio, 95)))
    entry = {"theta": [float(v) for v in theta], "spread": spread, "n_fit": len(fit)}
    for name, group in (("held", [r for r in sel if r["held"]]), ("r0", [r for r in sel if r["check"]])):
        if group:
            gx = np.array([design(kind, r) for r in group], dtype=float)
            gr = np.array([r["s"] for r in group]) / np.exp(model(kind, theta, gx))
            entry[name] = {"median_ratio": float(np.median(gr)), "min": float(gr.min()),
                           "max": float(gr.max()), "n": len(group)}
    if kind == "build":
        entry["c"], entry["a"], entry["beta"] = float(np.exp(theta[0])), float(theta[1]), float(np.exp(theta[2]))
    elif kind == "solve":
        entry["c"], entry["a"] = float(np.exp(theta[0])), float(theta[1])
    else:
        entry["c"], entry["a"], entry["b"] = float(np.exp(theta[0])), float(theta[1]), float(theta[2])
    held = entry.get("held", {}).get("median_ratio")
    entry["held_ok"] = held is None or (1 / 1.5 <= held <= 1.5)
    out[kind] = entry
print(json.dumps(out, indent=1))
