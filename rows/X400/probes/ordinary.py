import cleverly as c
from reproduce import f, cols, opts, name, make, warnings
warnings.simplefilter("ignore")
s = c.CausalStudy(f, design=c.LongitudinalTreatment(**cols))
for label in ("switch", "switch vs usual", name):
    for reverse in (False,True):
        plans = {"never":0,"always":1,label:(1,0)}
        if reverse:
            plans = {"never":0,label:(1,0),"always":1}
        for target in (c.RegimeMean,c.RegimeContrast):
            kw = {} if target is c.RegimeMean else dict(reference="never")
            r = s.estimate(target(plans, restricted_horizons=(2,), **kw), **opts)
            print(label,reverse,target.__name__,len(r.restricted_index))
            for k,v in r.parameter_keys.items():
                if name in k and ("t=1" in k or "rmst" in k):
                    print(k,v.regimen,v.reference,r.estimates[k].psi)
            if label==name and not reverse and not kw:
                try:
                    print(r.rmst(label,2).psi)
                except Exception as e:
                    print(str(e))

