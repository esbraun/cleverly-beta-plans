"""Run with the selected checkout first on PYTHONPATH. No fit is patched."""
from pathlib import Path
import sys
import warnings
import cleverly
import numpy as np
import pandas as pd
from cleverly.longitudinal import LTMLE, sequential
from tests.discrete_law_longitudinal import CellMeans

tree = sys.argv[1]
assert Path(cleverly.__file__).resolve() == Path(tree, "src/cleverly/__init__.py").resolve()
print(tree, "import verified")
warnings.simplefilter("ignore")
rows = []
for group in range(39):
    for arm in (0, 1):
        for j in range(6):
            dose = j % 2 if j else np.nan
            y1 = float(j == 0)
            y2 = float(y1 or (not arm and j == 1))
            weight = 1.000000001 if j in (2, 4) else 1.
            rows.append((group % 2, arm, dose, y1, y2, weight))
for n in (117, 0):
    extra = [(i % 2, 1, 1, 0., float("concordant" not in sys.argv), 0.) for i in range(n)]
    data = pd.DataFrame(rows + extra, columns=["W", "A", "B", "Y1", "Y2", "wt"])
    result = LTMLE(
        {"a": 1, "b": 0}, reference="b", horizons=[2], n_folds=1, random_state=31,
        simultaneous=False, treatment_learner=CellMeans(),
        outcome_learner=CellMeans(), pseudo_learner=CellMeans(),
    ).fit(data, baseline=["W"], treatment=["A", "B"], outcome=["Y1", "Y2"], weights="wt")
    fit = result.fits["a @ t=2"]
    est = result["risk_regimen[a @ t=2]"]
    print(len(data), est.inference, est.support.label, sequential.constant_nodes(fit),
          "psi %.10f" % est.psi, "node variance %.10f" % (est.node.node_variance if est.node else 0),
          "CI %.6f %.6f" % tuple(est.ci) if est.supplies_inference else "CI withheld")
    for cell in sequential.boundary_cells(fit):
        if getattr(cell, "order", None) is None:
            continue
        from cleverly.inference.node_variance import _significant
        live = cell.mass > 0
        assert np.all(fit.obs_weights[live] > 0)
        cuts = _significant(cell.order[live])
        print("cut, mass/n, followers", [(float(k), round(float(cell.mass[live][cuts==k].sum()/len(data)),6),
              int(cell.rows[live][cuts==k].sum())) for k in np.unique(cuts)])

