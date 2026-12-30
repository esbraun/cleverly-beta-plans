from options import *
from tests.unit.test_measured_targets import _study
from tests.unit.test_hazard_time_varying_multinode_study_design import _fit_key,study
from pytest import MonkeyPatch
def show(row,r):
    print(row)
    for k,e in r.estimates.items():
        if e._flag:
            print(k,e._hidden_factor,e.support._ordinary.label,e.support.label,e._flag in e.support.reason,e.support._ordinary.reason[:275])
for row in ("G29.g1","G63.multinode.cross_fitted","G63.multinode.in_sample"):
    show(row,_study(row))
for row,label in study.G63_MULTINODE_FITS.items():
    with MonkeyPatch.context() as patch:
        show(row,_fit_key(label,patch)[1])
