"""In-memory trial of the status only on the single-event fixtures."""
import inspect
from time import process_time
from check import sample, fit, SDR, IPSI, LTMLE, warnings, np
from both import panel
from cleverly.longitudinal import estimator as est
from cleverly.estimators.serialize import dumps, loads


def install():
    src = inspect.getsource(est._msm_estimates)
    key = "            if checked:\n                if failed[column]:"
    assert src.count(key)==1
    src = src.replace(key, """            if checked and data.is_survival and not msm_fit.nodes:
                for k,f in checked:
                    if failed[column] or loaded[:,k,column].any():
                        if constant_nodes(f):
                            inference = precedent_status((inference, CONSTANT_NODE_STATUS))
""" + key)
    exec("from __future__ import annotations\n"+src,vars(est))


def run():
    warnings.simplefilter("ignore")
    start = process_time()
    cases = [(sample(i),SDR,{}) for i in (0,6)]
    cases += [(sample(6),IPSI,dict(tilt=True)),(sample(1,weighted=True),LTMLE,{}),
              (sample(10,first=True),SDR,{}),(panel(205),SDR,dict(folds=5)),
              (sample(6),SDR,dict(folds=5,repeats=3))]
    before = [fit(d,c,**kw) for d,c,kw in cases]
    install()
    for (d,c,kw),old in zip(cases,before,strict=True):
        new = fit(d,c,**kw)
        names = list(new.estimates)
        for k,e in new.estimates.items():
            other = old.estimates[k]
            assert e.psi==other.psi and e.plugin_std_error==other.plugin_std_error
            if e.supplies_inference:
                assert e.ci==other.ci
        print(c.__name__,kw,[e.inference for e in new.estimates.values()])
        if d is cases[1][0]:
            r = loads(dumps(new))
            print(r.to_frame().columns.tolist())
            print(r.contrast(lambda x:x[0]+x[1],names).inference)
            print(r.contrast(lambda x:x[0],names[:1]).inference)
    print("CPU",process_time()-start)


if __name__=="__main__":
    run()
    for i,first in ((10,True),(6,False)):
        d = sample(i,first=first)
        for cls in (SDR,IPSI):
            r = fit(d,cls,tilt=cls is IPSI)
            f = r.msm_fits[0].fits[0]
            for step in f.steps:
                y = step.regression_target
                if y is None:
                    y = step.pseudo_outcome
                rows = step.trained_on & (f.obs_weights>0)
                values = y[rows]
                event = d.Y1 if step.time==1 else d.Y2-d.Y1
                print(i,cls.__name__,step.time,rows.sum(),event[rows].sum(),
                      values.min(),values.max(),est.constant_nodes(f),
                      r.estimates["msm_regimen[a]"].inference)
