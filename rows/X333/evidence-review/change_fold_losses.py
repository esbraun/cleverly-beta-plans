from change_common import *
x = frame([f[0] for f in FOLDS])
for name,o in (("additive msm",msm(additive=True)),("difference",contrast()),("log ratio",contrast("log_ratio"))):
    for c in CODINGS:
        try: r=fit(coded(x,c),targeting_scheme="fold",n_bootstrap=60,**o).single()
        except Exception as e: print(name,c,type(e).__name__,str(e)[:80]); continue
        b=r.bootstrap; e=list(r.estimates.values())[0]; print(name,c,"failed",b.n_failed,"counted",getattr(b,"n_unidentified","-"),"ci0",np.round(e.bootstrap.ci,3))
    r=fit(x,targeting_scheme="pooled",n_bootstrap=60,**o).single(); b=r.bootstrap;e=list(r.estimates.values())[0]; print(name,"pooled failed",b.n_failed,"counted",getattr(b,"n_unidentified","-"),"ci0",np.round(e.bootstrap.ci,3))
