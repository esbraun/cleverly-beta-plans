import sys, time
import numpy as np
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from cleverly.longitudinal import LTMLE
from tests.discrete_law_point_survival import survival_law, end_of_study_law, static, CellMeans, CellProbabilities
for law in [survival_law(), survival_law(causes=2), survival_law(with_l2=True), end_of_study_law(), end_of_study_law(with_l2=True)]:
    t0 = time.time()
    frame = law.frame()
    regs = {"a0": 0, "a1": 1, "a2": 2}
    res = LTMLE(regs, n_folds=1, outcome_learner=CellMeans(), treatment_learner=CellProbabilities(), censoring_learner=CellMeans()).fit(frame, **law.fit_columns())
    worst = 0; worst_ic = 0
    rows = law.first_row_of()
    for label, arm in regs.items():
        if law.kind == "end_of_study":
            keys = [(f"ey_regimen[{label}]", None, 1)]
        elif law.causes == 2:
            keys = [(f"cif_regimen[{label}, {c} @ t={h}]", h, code) for h in (1,2,3) for code, c in ((1,"relapse"),(2,"death"))]
        else:
            keys = [(f"risk_regimen[{label} @ t={h}]", h, 1) for h in (1,2,3)]
        for name, h, cause in keys:
            truth = law.functional(law.probs, static(arm), h, cause)
            worst = max(worst, abs(res[name].psi - truth))
            eif = law.eif(static(arm), h, cause)
            worst_ic = max(worst_ic, np.max(np.abs(res[name].influence_curve[rows] - eif)))
    print(law.kind, law.causes, law.with_l2, "N", law.n, "est err", worst, "ic err", worst_ic, round(time.time()-t0,1), "s")
