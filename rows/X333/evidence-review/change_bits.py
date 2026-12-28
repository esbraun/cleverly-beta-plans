from change_common import *
import sys, pickle
x = frame([f[0] for f in FOLDS]); y = frame(np.concatenate([f[:4] for f in FOLDS]), treated=np.tile([0.,1.],10)).assign(S=np.arange(N)%2)
out={}
for d,(df,o) in {"add fold":(x,dict(targeting_scheme="fold",**msm(additive=True))),"add pooled":(x,msm(additive=True)),"int fold":(y,dict(targeting_scheme="fold",**msm())),"int pooled":(y,msm()),"diff fold":(x,dict(targeting_scheme="fold",**contrast())),"diff strata":(y,dict(columns={"strata":"S"},**contrast())),"msm strata":(y,dict(columns={"strata":"S"},**msm(additive=True)))}.items():
    r=fit(df,n_bootstrap=20,**o).single(); b=r.bootstrap
    out[d]=(b.n_failed,getattr(b,"n_unidentified",None),{n:(e.psi,e.plugin_std_error,tuple(e.bootstrap.ci)) for n,e in r.estimates.items()},{n:v.tobytes() for n,v in b.draws.items()})
pickle.dump(out,open(sys.argv[1],"wb"))
