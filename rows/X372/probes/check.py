import warnings
from unittest.mock import patch
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from tests.unit import test_projection_basis_longitudinal as L
from cleverly.longitudinal import hazard as h

def run(d, shift, **kw):
    records = []
    walk = h.walk_curve
    def spy(*a, **k):
        state, f = walk(*a, **k)
        records.append(f)
        return state, f
    with warnings.catch_warnings(record=True) as w, patch.object(h, "walk_curve", spy):
        warnings.simplefilter("always")
        with patch.object(warnings, "simplefilter"):
            r = L.fit(d.assign(W=d.W+shift), **L.HAZARD, **kw)
    return r, list(r.estimates.values())[-1], records[0], sorted({x.category.__name__ for x in w})

def cell():
    d = L.frame(120, seed=0)
    d["W"] = (np.arange(120)<8).astype(float)
    d["wt"] = np.where(d.W, .001, 1.)
    d.loc[:7,"A"] = np.arange(8)%2
    d.loc[:7,["Y1","Y2"]] = 0
    return d

if __name__ == "__main__":
    for s in (0,1):
        r,e,f,w = run(cell(),s,step_size=.02,alpha=.9999995,
                      outcome_learner=DecisionTreeClassifier(random_state=0))
        print(s,e.psi,e.plugin_std_error,f.n_iter,f.converged,f.relative_score,w)
