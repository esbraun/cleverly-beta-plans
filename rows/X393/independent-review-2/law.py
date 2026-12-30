import warnings,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.longitudinal import LTMLE
import cleverly.longitudinal.estimator as E
warnings.simplefilter("ignore")
old,ref=E._separated,LTMLE.refit
def mark(self,*args,**kw):
    E._separated=lambda f: old(f) or any(s.fluctuation.failure=="bound_excludes_data" for s in f.steps)
    try: return ref(self,*args,**kw)
    finally: E._separated=old
n=m=t=0
from cleverly.inference.cluster_jackknife import jackknife_covariance
for seed in range(90000,90016):
    r=np.random.default_rng(seed)
    i=np.arange(96)
    a=i%2
    d=pd.DataFrame(dict(g=i//12,w=r.normal(size=len(i)),a=a,
        y=r.binomial(1,np.where(a,.08,.32))))
    def fit(fn,b):
        LTMLE.refit=fn
        x=LTMLE({"zero":[0],"one":[1]},n_folds=1,random_state=0,
            treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
            node_bounds=b,cluster_variance="jackknife").fit(
            d,baseline=["w"],treatment=["a"],outcome="y",id="g")
        return list(x.estimates.values())
    b={1:(.03,1.)}
    u,v,c=fit(ref,b)
    h,k,l=fit(mark,b)
    if v.supplies_inference and not k.supplies_inference:
        n+=1
        t+=c.ci[0]<=-.24<=c.ci[1]
        if seed==90000: print(k.jackknife.failures,l.inference)
        a=h.jackknife.covariance.leave_one_out
        fixed=np.sqrt(jackknife_covariance(np.nan_to_num(a)[:,[0,1,2]])[0,0])
        assert abs(fixed-u.std_error)<1e-15
        if u.std_error!=h.std_error:
            print(seed,u.std_error,h.std_error)
            m+=1
print(n,t,m)
