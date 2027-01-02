"""What else the inference boundary holds back: labels, cluster counts, df, notes. Tilt-only and mixed plans."""
from bound import *
f=panel(); f["g"]=np.arange(len(f))%24
for design in ({}, {"id":"g"}):
    out=[]
    for leak_on in (False,True):
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            if leak_on:
                # drop the boundary: _estimates reads the densities that the diagnostics hold
                store={}
                run=E.run_gformula
                def keepfits(*a,**k):
                    x=run(*a,**k); store.update({key:v.policy for key,v in x[0].items()}); return x
                E.run_gformula=keepfits
                byl=lambda fit:next(p for k,p in store.items() if k[0]==fit.regimen.label)
                E._estimates=lambda data,fits,*a,**k: orig(data,{key:replace(x,policy=byl(x)) for key,x in fits.items()},*a,**k)
            r=ParametricGFormula({**plans,"mix":DynamicRegimen("mix",(Q,Incremental(2.)))},n_draws=20,**o).fit(f,**roles,**design)
            E._estimates=orig
            if leak_on: E.run_gformula=run
        out.append({k:(round(e.psi,5),round(e.std_error,5),e.variance_source,e.inference,e.support.label,e.support.reason[:60],e.reference_df,np.round(e.ci,3).tolist()) for k,e in r.estimates.items()}); out[-1]["warn"]=sorted(str(w.message)[:140] for w in ws)
        out[-1]["notes"]=[x.text[:160] for x in r.summary().notes]
    print("==",design)
    for k in out[0]:
        if out[0][k]!=out[1][k]: print(k,"\n  kept   ",out[0][k],"\n  density",out[1][k])
