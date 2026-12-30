"""Ordinary calls, random folds chosen by the library: continuous outcome, k modifiers."""
import sys; from lib import *
from sklearn.linear_model import LinearRegression
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
def go(n,k,V,R,kind,strat='none',scheme='fold'):
    st=collections.Counter();c=[];p=[];v=[]
    X=['x%d'%j for j in range(k)]
    kw=dict(effect_modification=EffectModification(Linear(X),Modifiers(X))) if kind=='em' else dict(msm=MSM.linear(modifiers=tuple(X)))
    for s in range(R):
        r=np.random.default_rng(900+s); x=r.normal(size=(n,k)); a=r.permutation(np.arange(n)%2)
        y=x.sum(1)*.5+a*1.+r.normal(size=n)
        z=pd.DataFrame(x,columns=X).assign(a=a,y=y)
        try:
            b=TMLE(n_folds=V,targeting_scheme=scheme,stratify_folds=strat,outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),random_state=s,simultaneous=False,q_bounds=(-12.,12.),**kw).fit(z,outcome='y',treatment='a',covariates=X)
            b=b.single() if hasattr(b,'single') else b; E_=b.estimates
        except Exception as e: st[type(e).__name__+str(e)[:110]]+=1; continue
        if s==0: print(list(E_)[:4])
        name=[q for q in E_ if ('ntercept' in q if kind=='em' else q.endswith('a]') or q=='a' or 'reatment' in q)]
        e=E_[name[0]] if name else list(E_.values())[0 if kind=='em' else 1]
        t=1. 
        st[e.inference+'|'+e.support.label]+=1;p.append(e.psi)
        if e.supplies_inference:c.append(e.ci[0]<=t<=e.ci[1]);v.append(e.variance)
    print(kind,'n',n,'k',k,'V',V,strat,scheme,dict(st),'simvar %.4g mean/median rep %.4g %.4g cover %d/%d'%(np.var(p) if p else np.nan,np.mean(v) if v else np.nan,np.median(v) if v else np.nan,sum(c),len(c)),flush=True)
if __name__=='__main__':
    kind=sys.argv[1]
    if kind=='em':
        go(60,5,10,40,kind); go(60,4,10,40,kind); go(100,9,10,40,kind); go(100,7,10,40,kind); 
    else:
        go(60,4,10,40,kind); go(60,3,10,40,kind); go(100,8,10,40,kind); go(100,4,10,40,kind)
