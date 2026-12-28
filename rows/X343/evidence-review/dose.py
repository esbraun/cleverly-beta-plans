"""Finding 8: a continuous dose. Coverage of the modifier of a dose-response model, by whether the thin group varies, and what the leverage record receives."""
import sys,numpy as np,pandas as pd; from joblib import Parallel,delayed
def one(seed,k):
    import warnings; warnings.simplefilter('ignore')
    import cleverly.inference.influence as I
    from cleverly.estimators import TMLE; from cleverly.msm import MSM
    from sklearn.linear_model import LogisticRegression
    C={}
    if not hasattr(I,'_o'): I._o=I.msm_coefficients
    import cleverly.targets.base as B
    def m(*a,**q): C.update(phi=a[3].shape,arms=len(q['arms'])); return I._o(*a,**q)
    B.msm_coefficients=m
    r=np.random.default_rng(seed); n=600; v=np.zeros(n); v[:k]=1; x=r.normal(size=n); a=r.uniform(0,1,n); y=r.binomial(1,.35-.3*v)*1.
    try: res=TMLE(msm=MSM.linear(doses=(.1,.9),modifiers=('V',),interaction=False),outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0,simultaneous=False).fit(pd.DataFrame(dict(V=v,X=x,A=a,Y=y)),outcome='Y',treatment='A',treatment_kind='continuous',covariates=['V','X']).single()
    except Exception as e: return dict(err=repr(e)[:200])
    e=res.estimates[[z for z in res.estimates if '[V]' in z][0]]; lo,up=(e.ci_lower,e.ci_upper) if hasattr(e,'ci_lower') else e.ci
    return dict(k=k,silent=y[:k].sum()==0,inf=e.inference,shown=e.supplies_inference,cov=float(lo<=-.3<=up) if e.supplies_inference else np.nan,phi=str(C.get('phi')),received_on_grid=C.get('arms'))
if __name__=='__main__':
    t=pd.DataFrame(Parallel(4)(delayed(one)(s,k) for k in (24,40) for s in range(int(sys.argv[1])))); t.to_csv('dose.csv',index=False)
    if 'err' in t: print(t.err.value_counts().head()); t=t[t.err.isna()]
    print(t.groupby(['k','silent','inf','phi']).agg(n=('cov','size'),shown=('shown','sum'),cov=('cov','mean')).round(3).to_string())
