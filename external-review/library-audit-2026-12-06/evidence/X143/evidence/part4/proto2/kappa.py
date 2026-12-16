"""Largest fold condition number kappa of J_k per agreement cell, as the streamed _stacks computes it."""
import pickle, sys, warnings
import numpy as np
warnings.simplefilter("ignore")
from cleverly.sensitivity import omitted_variable_bounds
import cleverly.sensitivity.omitted_variable as ov
import stream2
ov.plugin_mechanism_term = stream2.plugin_mechanism_term
conds = []
_eigvalsh = np.linalg.eigvalsh
def eigvalsh(a, *x, **k):
    v = _eigvalsh(a, *x, **k); conds.append(float(v.max() / v.min()) if v.min() > 0 else float("inf")); return v
np.linalg.eigvalsh = eigvalsh
_pie = stream2._pseudo_inverse_eigh
def pie(m, rank):
    out = _pie(m, rank); conds.append(out[1]); return out
stream2._pseudo_inverse_eigh = pie
for arg in sys.argv[1:]:
    path, key = arg.split("|")
    res = pickle.load(open(path, "rb"))
    conds.clear()
    b = omitted_variable_bounds(res, key, nu2_estimator="plugin")
    print(path.rsplit("/", 1)[1], key, "folds", len(conds), "kappa max %.3g" % max(conds), flush=True)
