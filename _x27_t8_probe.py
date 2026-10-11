import sys
sys.path[:0]=["C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27"]
import numpy as np
import tests.unit.test_cross_fitted_longitudinal_msm as m
_flip_one_outcome=m._flip_one_outcome; fit_dose=m.fit_dose; NEIGHBOURS=m.NEIGHBOURS
frame, flipped, row = _flip_one_outcome()
a = fit_dose(frame, **NEIGHBOURS); b = fit_dose(flipped, **NEIGHBOURS)
folds=a.folds.assignment; own = folds==folds[row]
print(row, frame.loc[row, ["A1","A2","C1","C2","Y"]].tolist())
for la, lb in zip(a.msm_fits[0].fits, b.msm_fits[0].fits):
    for s1, s2 in zip(la.steps, lb.steps):
        d = s1.initial != s2.initial
        print(la.regimen.label, s1.time, d[own].sum(), d[~own].sum(), s1.trained_on[row])
