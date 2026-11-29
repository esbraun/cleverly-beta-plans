"""Rev 3 cell classification under the harness rule.

Prediction of a cell's standardized bias in its own empirical SD (the unit of
`standardized_bias_verdict`, tests/studies/evidence/inference.py:168) = population TMLE-limit bias
in efficient SD (final3.py, damped solver, truncation) / the pilot's ownSD/effSD (ownsd.py).
The pilot's own finite-n mean/ownSD is shown beside it.  P(discriminated) is
`bias_discriminated_probability` (tests/studies/repeated_sizing.py:198):
Phi(sqrt(R)(|gap| - 0.25) - 2.5758).  P(equivalent) is the bias rule at the pilot mean.
Usage: classify3.py <static|ipsi> <final3 output[,output...]> <ownsd output> [R]"""
import re, sys, numpy as np
from scipy.stats import norm
fam = sys.argv[1]; sys.argv = sys.argv[1:]
R = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
z = 2.5758; m = 0.25
lim = {}
for line in (l for f in sys.argv[1].split(",") for l in open(f)):
    if not line.startswith("  ") or "|" not in line:
        continue
    parts = line.split("|"); cell = parts[0].strip()
    for p in parts[1:]:
        vals = [float(x) for x in re.findall(r"[+-]\d+\.\d+", p.split("(")[0])]
        if (fam == "static" and len(vals) == 3) or (fam == "ipsi" and len(vals) == 6):
            lim[cell] = vals
own = {}
for line in open(sys.argv[2]):
    if " R=" not in line:
        continue
    cell = line.split()[2]
    own[cell] = ([float(x) for x in re.findall(r"mean/ownSD ([+-]\d+\.\d+)", line)],
                 [float(x) for x in re.findall(r"ownSD/effSD (\d+\.\d+)", line)],
                 re.findall(r"\| (\S+): mean", line))
pdisc = lambda g: norm.cdf(np.sqrt(R) * (abs(g) - m) - z)
pequ = lambda b: norm.cdf(np.sqrt(R) * (m - b) - z) - norm.cdf(-np.sqrt(R) * (m + b) + z)
print(f"R = {R}: P(disc) >= 0.999 needs |own-SD bias| >= {m + (z + 3.0902) / np.sqrt(R):.3f}")
for cell, (mo, ratio, keys) in own.items():
    if cell not in lim:
        print(f"{cell:10s} no limit"); continue
    L = lim[cell]
    pred = [a / b for a, b in zip(L, ratio)]
    k = int(np.argmax(np.abs(pred)))
    pd_pred, pd_pilot = pdisc(pred[k]), pdisc(mo[k])
    pe = min(pequ(abs(x)) for x in mo)
    kind = ("must fail" if pd_pred >= 0.999 and pd_pilot >= 0.999 else
            "consistent" if max(abs(x) for x in pred) <= 0.01 and pe >= 0.999 else "reading")
    print(f"{cell:10s} pred(own) " + " ".join(f"{x:+.2f}" for x in pred) + " | pilot " +
          " ".join(f"{x:+.2f}" for x in mo) + f" | largest {keys[k]} pred {pred[k]:+.3f} P(disc|pred) {pdisc(pred[k]):.4f}"
          f" P(disc|pilot) {pdisc(mo[k]):.4f} worst P(equiv|pilot) {min(pequ(abs(x)) for x in mo):.4f} -> {kind}")
