"""Coverage of the calibration slope of an external score with 48 high values, by whether their outcomes vary. Risks .02 and .12 by arm there, .4 elsewhere."""
import sys; sys.path.insert(0,sys.argv[2])
import numpy as np,pandas as pd,warnings
from joblib import Parallel,delayed
import os; N0=int(os.environ.get("ROWS",600))
C2={}
def share(C,a,v,y,c):
    # the share of plan 2.2 for the slope of the first score: a projection of a contrast, one block
    p,J,cor=C['c']; b=p[0]; n=len(y); u=np.eye(cor.curve.shape[1])[2]; g0=np.linalg.inv(J).T@u; g=b.loading.T@g0
    eta=((np.asarray(b.design)@g).reshape(n,-1)*np.asarray(b.score).reshape(n,-1)).sum(1); res=np.asarray(b.residual)
    l=(np.c_[np.ones(n),v-v.mean()]@np.linalg.lstsq(np.c_[np.ones(n),v-v.mean()],eta/np.where(a==1,2.,-2.),rcond=None)[0])*(2*a-1)
    D=np.c_[np.c_[np.ones(n),v]*(a==1)[:,None],np.c_[np.ones(n),v]*(a==0)[:,None]]; h=l*2; ab=np.linalg.lstsq(D,h,rcond=None)[0]
    import sim; return sim.share2([(l,eta,2*sim.part(D,y,ab)/2,y,np.mean(res**2))],np.sum(cor.curve[:,2]**2))[-1]
def one(seed,k,cf,n=N0):
    warnings.simplefilter('ignore')
    from cleverly import CausalStudy,ConditionalContrast,PointTreatment
    from cleverly.bases import Linear,Modifiers
    import cleverly.effect_curves as ec
    if not hasattr(ec,'_o'):
        ec._o=ec.correct
        def cc(p,J,*q,**w): C2['c']=(p,J,ec._o(p,J,*q,**w)); return C2['c'][2]
        ec.correct=cc
    from sklearn.linear_model import LogisticRegression
    r=np.random.default_rng(seed); a=r.permutation(np.arange(n)%2); v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k); hi=v>.5; y=r.binomial(1,np.where(hi,.02+.1*a,.4))*1.; Z=np.c_[np.ones(n),v]; tv=np.linalg.lstsq(Z,.1*hi,rcond=None)[0][1]
    f=pd.DataFrame(dict(W=v,S=v,A=a,Y=y)); kw=dict(cross_fit=False) if not cf else dict(n_folds=5)
    try:
        e=CausalStudy(f,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W',))).identify(ConditionalContrast(Modifiers(['W']),scale='difference',model=Linear(['W'])))
        s=e.assess_score('S',computed_from=['W'],score_kind='external',scale='difference',outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),random_state=0,**kw); c=s.estimates['calibration[S]']
        lo,up=(c.ci_lower,c.ci_upper) if hasattr(c,'ci_lower') else c.ci
    except Exception as x: return dict(err=repr(x)[:120])
    h=[np.ptp(y[:k][a[:k]==q])==0 for q in (0,1)]
    return dict(k=k,cf=cf,case='both arms silent' if all(h) else 'one arm silent' if any(h) else 'varies',status=s.status,inf=c.inference,label=c.support.label,share=share(C2,a,v,y,c),shown=c.supplies_inference,cov=float(lo<=tv<=up) if c.supplies_inference else np.nan)
if __name__=='__main__':
    import scorecov as X
    t=pd.DataFrame(Parallel(4)(delayed(X.one)(s,k,cf) for k in (24,) for cf in (False,True) for s in range(int(sys.argv[1])))); t.to_csv('scorecov.csv',index=False)
    if 'err' in t: print(t.err.value_counts().head()); t=t[t.err.isna()]
    print(t.assign(rule=np.where(t.share>.1,'withholds','shows')).groupby(['k','cf','case','status','label','rule']).agg(n=('cov','size'),shown=('shown','sum'),cov=('cov','mean')).round(3).to_string())
