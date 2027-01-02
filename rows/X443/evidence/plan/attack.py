import sys
if "trial" in sys.argv:
    import trial
from reach import *
from tests.unit.test_level_bound import _gain
from cleverly.longitudinal.estimator import _refit_bound
from dataclasses import replace
warnings.simplefilter("ignore")
for plain in [True,False]:
    for share in [.3,.5]:
        f=fit(plain,share=share)
        p=f["ate_regimen[two vs one @ t=3]"]
        ids={k:f.contrast(lambda x:x[0],[k],scale="level") for k in (a,b)}
        print("hazard",plain,share,summary(p),bool(p.components),summary(linear(ids)))
        for w in [.5,1.,-1.,1e-150]:
            q=_gain(f.estimates,[a,b],w)
            print(w,q.inference,q.support.label,q._added, q.ci if q.supplies_inference else "-")
        if not plain and share==.3:
            h=f.contrast(lambda x:x[0]-x[1],[a,b],gradient=lambda x:[1+5.01e-10,-1+5.01e-10])
            print("rounded",summary(h),bool(h.components),len(h._level_records),summary(linear({**f.estimates,"h":h})))
unit,at=spaced.__wrapped__()
keys=["risk_regimen["+k+" @ t=1]" for k in ("mix","fixed")]
for d in [1e-150,1e-90,.5,1.,30.]:
    r=loads(dumps(at(d)))
    z=_refit_bound(r,r.repeats[0],(.01,1.))
    for stage,es in [("replay",z.estimates),("saved",r.estimates),("reverse",dict(reversed(r.estimates.items())))]:
        p=_gain(es,keys,1.)
        q=_gain(es,keys[::-1],d)
        print(d,stage,p.inference,q.inference,p.ci if p.supplies_inference else "-",q.small_sample_df)
        if "trial" in sys.argv:
            assert p.supplies_inference and q.supplies_inference
            np.testing.assert_allclose(np.array(q.ci)/d,-np.array(p.ci)[::-1],atol=1e-14)
p=_gain(unit.estimates,keys,1)
for kw in [dict(_fold_diagnostic=True),dict(_level_records=()),dict(inference="separated_score_plugin",_level_loss=None)]:
    h=replace(p,**kw)
    for order in (keys,keys[::-1]):
        assert not _gain({**unit.estimates,"h":h},order,.5).supplies_inference
print("six veto checks passed")
