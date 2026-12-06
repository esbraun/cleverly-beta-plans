"""X146 probe 13 (from findings review 2): the declared-atom dose density reaches the two-class swap (X146-F8, X146-F2).

Part 1: atoms (0, 5) with every row on an atom; the atom classifier gets labels {1, 2} and its
probabilities come back swapped. Part 2: the unit form on labels {1, 2} and the [0, 2] control.

Run: python -I p13_atom_density_swap.py
"""

"""Review 2: a dose whose every row is one of two declared atoms -> wanted classes (1, 2)."""
import warnings, numpy as np
warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly.estimators._nuisance import fit_mixed_density
from cleverly.learners.crossfit import Folds
from cleverly import SuperLearner
rng = np.random.default_rng(0)
n = 4000
x = rng.normal(size=(n, 2))
p5 = 1 / (1 + np.exp(-(1.2 + x[:, 0])))           # P(A = 5 | x), mean about 0.73
a = np.where(rng.uniform(size=n) < p5, 5.0, 0.0)   # every row at an atom
w = np.ones(n)
folds = Folds(np.arange(n) % 3, 3)
print("share A=5:", (a == 5).mean(), " mean true P(A=5):", p5.mean())
for name, lr in [("logistic", LogisticRegression()),
                 ("SL clf", SuperLearner(library=[("lr", LogisticRegression())], task="classification", n_folds=3, random_state=0))]:
    try:
        dens, _ = fit_mixed_density(lr, x, a, w, folds, atoms=(0.0, 5.0))
        p = np.asarray(dens.atom_probabilities)
        print(name, "atoms", dens.atoms, "mean p_k:", p.mean(0).round(3),
              "corr(p[A=5], true):", np.corrcoef(p[:, 1], p5)[0, 1].round(3))
    except Exception as e:
        print(name, "FAIL", type(e).__name__, str(e)[:200])
# mixed case (some rows off-atom) for contrast: wanted (0, 1, 2), multi-class branch
a2 = a.copy(); off = rng.uniform(size=n) < 0.3; a2[off] = rng.uniform(1, 4, size=off.sum())
dens, _ = fit_mixed_density(LogisticRegression(), x, a2, w, folds, atoms=(0.0, 5.0))
print("mixed: mean p_k", np.asarray(dens.atom_probabilities).mean(0).round(3),
      "observed shares", [(a2 == 0).mean().round(3), (a2 == 5).mean().round(3)])


# Part 2: unit form
import numpy as _np
from sklearn.linear_model import LogisticRegression as _LR
from cleverly.learners._fitting import predict_probabilities as _pp
_rng = _np.random.default_rng(3)
_x = _rng.normal(size=(4000, 2))
_y = _np.where(_rng.uniform(size=4000) < 1 / (1 + _np.exp(-(1.5 + _x[:, 0]))), 2, 1)
_m = _LR().fit(_x, _y)
print("unit [1,2]: mean", _np.round(_pp(_m, _x, [1.0, 2.0]).mean(0), 3), "share label 2", round(float((_y == 2).mean()), 3))
_y0 = _np.where(_y == 1, 0, 2)
_m0 = _LR().fit(_x, _y0)
print("control [0,2]: mean", _np.round(_pp(_m0, _x, [0.0, 2.0]).mean(0), 3), "share label 2", round(float((_y0 == 2).mean()), 3))
