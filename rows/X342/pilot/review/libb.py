import warnings,numpy as np
from hardlib import L,fit
from tests.studies import clustered_in_sample_tmle as K
def whole(J,k,s):
    warnings.simplefilter('ignore'); r=np.random.default_rng([342,55,J,s+1]); a=(r.permutation(J)<k).astype(int); cl=np.repeat(np.arange(J),20); w=r.normal(size=(J,2))[cl]
    u=r.uniform(.15,.65,J)[cl]+.1*a[cl]; f=L._covariate_frame(w); f["A"]=a[cl]; f["Y"]=(r.random(J*20)<u).astype(float); f["cluster"]=cl
    x=fit(f); T=dict(ate=.1,ey1=.5,ey0=.4,rr=1.25); T["or"]=1.5
    return [(e.ci[0]<=v<=e.ci[1],np.log(e.psi/v) if q in("rr","or") else e.psi-v,e.std_error,e.support.label=="supported" and e.support.row=="T12") for q,v in T.items() for e in [x[q]]]
def old(law,J,s):
    warnings.simplefilter('ignore'); x=K.fit_result(K.draw(law,J,900000+s)); T=K.law_truth(law)
    out=[]
    for q,v in T.items():
        n=q.removeprefix("log_"); e=x[n]
        lg=n in("rr","or"); t=v if (q.startswith("log_") or not lg) else np.log(v)
        ci=np.log(e.ci) if lg else e.ci; p=np.log(e.psi) if lg else e.psi
        out.append((ci[0]<=t<=ci[1],p-t,e.std_error,e.support.label=="supported"))
    return out
