"""Descriptive checks on the X401 draws, no study seeds."""
from collections import Counter
from time import process_time
from check import sample, exposed, fit, SDR, IPSI, np, warnings
from both import panel
from cleverly.longitudinal.sequential import constant_nodes


def describe(d, cls, **kw):
    r = fit(d,cls,**kw)
    m = r.msm_fits[0]
    e = r.estimates["msm_regimen[a]"]
    flags = {f.regimen.label:constant_nodes(f) for f in m.fits}
    return e,flags,m


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    start = process_time()
    for cls in (SDR,IPSI):
        rows = []
        for i in range(200):
            d = sample(i)
            if not exposed(d):
                continue
            e,flags,m = describe(d,cls,tilt=cls is IPSI)
            if e.inference!="influence_curve":
                continue
            assert flags=={"a":(2,),"b":()}
            assert e.ci is not None
            rows.append((i,e.ci[0]<=-.152<=e.ci[1],e.deciding[0].silent_share))
        print(cls.__name__,len(rows),sum(x[1] for x in rows),rows)
    for i in (9,10):
        e,flags,m = describe(sample(i,first=True),SDR)
        step = m.fits[0].steps[0]
        y = step.regression_target if step.regression_target is not None else step.pseudo_outcome
        print(i,flags,np.ptp(y[step.trained_on]),e.inference,e.psi)
    print(process_time()-start)
    counts = Counter()
    v = .8*(.055*.945+.001*.999)/(2400*.5*.06)
    for i in range(200,3200):
        d = panel(i)
        if d.Y2[d.B==1].sum() or d.A[d.B==1].nunique()!=2:
            continue
        e,flags,m = describe(d,SDR)
        assert flags=={"a":(2,),"b":(2,)} and e.supplies_inference
        radius = e.ci[1]-e.psi
        oracle = radius*np.sqrt(1+v/e.plugin_std_error**2)
        err = abs(e.psi-.0432)
        counts["base"] += int(err<=radius)
        counts["oracle"] += int(err<=oracle)
        counts["zero"] += int(e.deciding[0].silent_share==0)
        counts["zero miss"] += int(e.deciding[0].silent_share==0 and err>radius)
        if i==205:
            print("205",e.deciding[0].silent_share,e.psi,oracle)
    print(counts,process_time()-start)
    import check
    from cleverly._model_scope import _row_support
    from cleverly.interventions import Incremental
    for delta in (1e-12,2.):
        check.Incremental = lambda _: Incremental(delta)
        try:
            e,flags,m = describe(sample(6),IPSI,tilt=True)
        finally:
            check.Incremental = Incremental
        step = m.fits[0].steps[-1]
        w = abs(step.clever[step.trained_on])
        print("policy",delta,w.min(),w.max(),flags,e.inference)
    for scale in (1.,1e9,1e-9):
        for eps in (0.,1e-6,1e-11):
            x = np.tile([[1.,scale],[1.,-eps*scale]],(600,1,1))
            _,loaded,failed = _row_support(x,np.ones(600),np.ones((600,2)),np.ones((600,2)))
            print(scale,eps,loaded[0].tolist(),failed.tolist())
    print("CPU",process_time()-start)
