import proto
from tests.unit.test_separable_effects_law import _law, _fit, _name, LongitudinalData
l=_law()
f=l.frame().sample(frac=1,random_state=91)
for v in (False,True):
    if v: f.loc[(f.A==0)&f.R3.notna(),"R3"]=0.
    r=_fit(LongitudinalData.from_frame(f,**l.fit_columns()))
    e=r.estimates[_name("sep","relapse",3)]
    fit=next(x for x in r.fits.values() if x.regimen.label=="sep" and x.horizon==3 and x.cause=="relapse")
    flat=proto.constant_levels(r.data,fit)
    print(v,e.supplies_inference,round(e.psi,8),round(e.plugin_std_error,8),
          flat,any(a==1 for t,a in flat))
