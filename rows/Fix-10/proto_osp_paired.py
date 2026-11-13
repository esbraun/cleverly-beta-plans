"""Paired old/new refit of the option-stopping-point step-bound cell on the first K replicates."""
import sys, time, warnings, numpy as np, pandas as pd
from scipy.optimize import brentq
from cleverly.fluctuation import iterative as it
from cleverly.utils.bounds import expit
from tests.studies import option_stopping_point_properties as P
from tests.studies import canonical_option_stopping_point as S
EPS = np.finfo(float).eps
old = it._bounded_step
def exact_step(x, y, offset, weights, score, delta, search):
    direction = score / np.linalg.norm(score)
    if not search: return delta * direction, delta
    total = float(weights.sum()); c = x @ direction
    if total <= 0.0 or not np.any(c): return np.zeros_like(direction), 0.0
    g = lambda t: -float(np.sum(weights * (y - expit(offset + t * c)) * c)) / total
    if not g(0.0) < 0.0: return np.zeros_like(direction), 0.0
    if g(delta) <= 0.0: t = delta
    else: t = brentq(g, 0.0, delta, xtol=1e-300, rtol=4 * EPS, maxiter=200)
    return t * direction, t
K = int(sys.argv[1])
rows = pd.read_parquet("tests/canonical/option_stopping_point/property-replicates.parquet")
cell = rows[rows.cell == "binary_ss_newton_step_bound__widened"].set_index("replicate")
out = []
for r in range(K):
    frame, truth = P._draw((("binary", r, P.CALIBRATION_N, P.REPLICATES),))
    res = {}
    for name, fn in (("old", old), ("new", exact_step)):
        it._bounded_step = fn
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            f = S.STREAMS["binary"].fits["ss_newton_step_bound"](frame)
        flu = f.fluctuations["mean"]
        res[name] = (f.estimates["ate"].psi, f.estimates["ate"].std_error, flu.n_iter, flu.rule_ratio, float(np.linalg.norm(flu.epsilon)))
    out.append((r, res["old"][0] - cell.loc[r, "estimate"], res["new"][0] - res["old"][0], res["new"][1] - res["old"][1],
                res["old"][2], res["new"][2], res["old"][3], res["new"][3], res["old"][4], res["new"][4]))
d = pd.DataFrame(out, columns=["r", "old_vs_committed", "d_psi", "d_se", "it_old", "it_new", "ratio_old", "ratio_new", "len_old", "len_new"])
print("old vs committed max", d.old_vs_committed.abs().max())
print("max |d_psi|", d.d_psi.abs().max(), "max |d_se|", d.d_se.abs().max())
print("n_iter differ", (d.it_old != d.it_new).sum(), "n_iter dist", d.it_new.value_counts().to_dict())
print("steps at bound (new len == 0.05*k)", (np.isclose(d.len_new, 0.05 * d.it_new, rtol=0, atol=1e-15)).sum())
print("min |ratio-1|", (d.ratio_new - 1).abs().min(), "max ratio", d.ratio_new.max())
print("max |len_new - len_old|", (d.len_new - d.len_old).abs().max())
