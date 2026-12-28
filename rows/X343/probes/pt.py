import sys,warnings,time; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); warnings.simplefilter('ignore')
import numpy as np,pandas as pd
import cleverly.inference.influence as I, cleverly.inference._projection_leverage as L
from cleverly.longitudinal._structural_leverage import one_value_rows, events_behind
from cleverly.estimators import TMLE; from cleverly.bases import Linear, Modifiers
from cleverly.msm import MSM
from cleverly.effect_modification import *
import cleverly.effect_modification as EM
from sklearn.linear_model import LinearRegression, LogisticRegression
from joblib import Parallel, delayed
from scipy import stats
try: from cleverly.bases import Linear
except Exception:
    import importlib,re,subprocess
    m=re.search(r'from (\S+) import .*Linear',open('tests/unit/test_projection_deciding_outputs.py').read()); Linear=getattr(importlib.import_module(m.group(1)),'Linear')

CAP={}; _c=I.correct
def cc(pieces,jac,n,**k):
    r=_c(pieces,jac,n,**k); CAP['p']=(pieces,jac,r); return r
I.correct=cc
def one(kind,law,seed):
    law0=law
    warnings.simplefilter('ignore')
    r=np.random.default_rng(seed); n=600;k=12
    if '@' in law: law,k=law.split('@'); k=int(k)
    a=r.binomial(1,.5,n)*1.; x=r.normal(size=n); v=np.zeros(n); v[:k]=1; u=r.uniform(0,2,n); b=law[0]=='b'
    l=law.lstrip('b')
    if l=='plain': pr=np.where(v==1,.1,.5); t=-.4
    if l=='dose': v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k); pr=.3-.2*v; t=-.2
    if l=='low': b=True; v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k); pr=.3-.25*v; t=-.25
    if l=='eff9': pr=np.where(v==1,.1+.8*a,.3+.2*a); t=.6
    if l=='eff8': pr=np.where(v==1,.15+.7*a,.3+.2*a); t=.5
    if l=='low5': b=True; pr=np.where(v==1,.05,.5); t=-.45
    if l=='mods':
        B=[r.binomial(1,q,n)*1. for q in(.5,.3,.1)]; pr=np.full(n,.05); t=0; v=B[2]
    if l=='eff': pr=np.where(v==1,.1+.4*a,.3+.2*a); t=.2
    if l=='deff': v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k); pr=.2+.1*a+a*.5*v-.1*v; t=.5
    y=r.binomial(1,pr)*(1. if b else u)
    f=pd.DataFrame(dict(V=v,X=x,A=a,Y=y)); cov=['V','X']
    if l=='mods': f['X']=B[0]; f['Z']=B[1]; cov=['V','X','Z']
    kw=dict(outcome_learner=LinearRegression() if not b else LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0,simultaneous=False)
    if not b: kw['q_bounds']=(0,2)
    if kind=='cate':
        kw['effect_modification']=EffectModification(Linear(cov),Modifiers(cov),'difference'); t={'eff':.2,'deff':.5,'eff9':.6,'eff8':.5}.get(l,0)
    else:
        kw['msm']=MSM(design=lambda A,W: np.column_stack([np.ones(len(W)),np.full(len(W),float(A))]+[np.asarray(W[c],float) for c in cov]),terms=['1','a']+cov,design_kind='known')
    try: res=TMLE(**kw).fit(f,outcome='Y',treatment='A',covariates=cov).single()
    except Exception as e: return dict(kind=kind,law=law,err=repr(e)[:200])
    if 'p' not in CAP: return dict(kind=kind,law=law,err='nocap')
    ks=[z for z in res.estimates if '[V]' in z]; e=res.estimates[ks[0]]
    pieces,jac,cor=CAP['p']; p=jac.shape[0]; j=1 if kind=='cate' else 2
    W=np.column_stack([np.ones(n)]+[f[c] for c in cov])
    D=np.hstack([W*(a==1)[:,None],W*(a==0)[:,None]]) if kind=='cate' else np.column_stack([np.ones(n),a]+[f[c] for c in cov])
    fl=one_value_rows(D,np.ones(n),y)
    pc=pieces[0]; g=pc.loading.T@np.linalg.inv(jac).T@np.eye(p)[j]
    h=(np.asarray(pc.score)[:,0]*(np.asarray(pc.design)[:,0]@g)); s2=np.mean(np.asarray(pc.residual)**2)
    v0=h**2*s2; root=L._piece_block(pieces[1],np.arange(n))[1]; g1=pieces[1].loading.T@np.linalg.inv(jac).T@np.eye(p)[j]
    tot=v0.sum()+((root@g1)**2).sum()
    df=cor.design.deciding_dfs(np.eye(p)[j][None])[0]
    se=np.sqrt(np.sum(cor.curve[:,j]**2))/n; crit=stats.t.ppf(.975,df) if df<39 else 1.96
    ev=events_behind(v0,np.unique(y,return_inverse=True)[1])
    ll=(W@np.linalg.inv(jac).T@np.eye(p)[j])*(2*a-1) if kind=='cate' else D@np.linalg.inv(jac).T@np.eye(p)[j]
    import sim; V=np.sum(cor.curve[:,j]**2); g0=np.linalg.inv(jac).T@np.eye(p)[j]; lp=sim.part(D,y,np.concatenate([g0,-g0]) if kind=='cate' else g0); cs=sim.share2([(ll,h,np.divide(h*lp,ll,out=np.zeros(n),where=ll!=0),y,s2)],V)
    vr=f['V'].to_numpy(float); Zr=np.column_stack([np.ones(n),x]+([a] if kind!='cate' else [])); rv=np.abs(vr-Zr@np.linalg.lstsq(Zr,vr,rcond=None)[0])
    thin=vr>.5; sets=[thin&(a==q) for q in(0,1)] if kind=='cate' else [thin]
    cst=any(np.ptp(y[q])==0 for q in sets if q.any()); tp=any(np.ptp(y[q&(rv>=np.quantile(rv[q],.25))])==0 for q in sets if q.any())
    return dict(const=cst,top=tp,law=kind+'-'+law0,coef=0,s2=v0[fl].sum()/tot,e2=ev,**{'c%g'%c:q for c,q in zip(sim.CUTS,cs)},kind=kind,shown=e.supplies_inference,status=e.inference,s=v0[fl].sum()/tot,e=ev,cov=abs(e.psi-t)<=crit*se,se=se,est=e.psi)
if __name__=='__main__':
    t0=time.time()
    R=Parallel(4)(delayed(one)(k,l,s) for k in('cate','msm') for l in('plain','bplain','dose','bdose','mods','bmods') for s in range(int(sys.argv[1])))
    t=pd.DataFrame(R); 
    if 'err' in t: print(t.err.value_counts())
    t=t[t.shown.notna()]
    def g(d):
        q=lambda m:f"{int(m.sum())}:{d['cov'][m].mean():.3f}" if m.any() else '0'
        sh=d.shown.astype(bool); w=(d.s>.1)|(d.e<.5)
        return pd.Series(dict(shown=q(sh),s10=q(sh&(d.s>.1)),e=q(sh&(d.e<.5)),kept=q(sh&~w),withheld_new=q(sh&w),now_with=q(~sh),relaxed=q(~sh&~w)))
    print(t.groupby(['kind','law']).apply(g,include_groups=False).to_string(),time.time()-t0)
