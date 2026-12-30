from options import *
from cleverly.longitudinal.estimator import _refit_bound
from cleverly.assessment import _experimental_note
from cleverly.plotting._core import estimate_interval
from cleverly.validation.refute import _z_clause
for n in (120,400):
    frame,_=make_longitudinal(n=400,seed=0)
    model=IPSI(TILTS,**longitudinal_learners(n_bootstrap=24,simultaneous=True))
    r=model.fit(frame.iloc[:n],outcome="Y",**LONGITUDINAL_NODES)
    k="ate_regimen[odds x2 vs natural course]"
    e=r[k]
    line(str(n),e)
    check(str(n),r)
    print("fast",model._bootstrap_estimates(r.data)[k])
    for b in (r.config.g_bounds,(.05,1.)):
        x=_refit_bound(r,r.repeats[0],b).estimates[k]
        line(str(b),x)
    note="Few of the rows that decide this contrast"
    test=e.wald_test(null=0.)
    print("refuter",_z_clause(e,test,test.statistic,unit="SE",reference="zero"))
    print("assess",type(r.assess(random_state=0)).__name__)
    for key,value in dict(summary=r.summary(),assessment=_experimental_note(r),plot=estimate_interval(e),
                          row=e.to_dict(),table=r.to_frame()["support_reason"].tolist()).items():
        shown=note in " ".join(str(value).split())
        print(key,shown)
        assert shown==bool(e._flag)
    derived=r.contrast(lambda v:2*v[0],[k],name="double")
    assert bool(derived._flag)==bool(e._flag) and not derived._added
    print("derived",derived.support.label,derived._flag)
