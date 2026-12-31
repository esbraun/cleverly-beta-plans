"""Paired residual-only control, ten folds, assignment balanced over folds."""
from law import *
from scipy.special import stdtrit
from cleverly.inference.delta import cornish_fisher_factor
from pathlib import Path
import time
class Flat(Exact):
    def predict(self,X):
        return (5+np.asarray(X)[:,0])/20
def limits(e,pt,c,cv):
    l=e.leverage
    N=c.shape[1]
    sq=(c*c).sum(1)
    se=np.sqrt(sq*(l.multiplier if l else 1)/(N*(N-int(not cv))))
    u=c if cv else c-c.mean(1,keepdims=True)
    ss=(u*u).sum(1)
    with np.errstate(all='ignore'):
        nu=2*ss**2/((u**4).sum(1)-ss**2/(np.abs(c)>1e-12*np.abs(c).max(1,keepdims=True)).sum(1))
        nu=np.where((nu>0)&np.isfinite(nu),nu,1e10)
        df=np.maximum(np.minimum(nu,l.df),l.reference_floor) if l else np.maximum(nu,5)
        shift=np.where(ss>0,(u**3).sum(1)/ss**1.5,0)*cornish_fisher_factor(.05)/6
    q=stdtrit(np.minimum(df,1e8),.975)
    return pt-se*(q+np.maximum(-shift,0)),pt+se*(q+np.maximum(shift,0)),se
def run(m,scheme):
    V=10
    z=sample(m,391,pad=m==1)
    j=np.array([j for _,j in random_partition(len(z),V,seed=0)])
    a=z.a.values[j]
    rng=np.random.default_rng([396,m])
    R=4000
    err=rng.uniform(-1,1,(R,V,j.shape[1]))
    z.loc[j.ravel(),'y']=(5+a+err[0]).ravel()
    b=fit(z,estimands=('ey1','ey0','ate'),n_folds=V,cv_evaluation=True,targeting_scheme=scheme,
        outcome_learner=Flat(),fluctuation='linear',treatment_learner=DummyClassifier(strategy='uniform'),
        g_bounds=(.05,.95)).single()
    w=z.w.values[j]
    D={}
    for arm in [0,1]:
        mask=w*(a==arm)
        axes=(2,) if scheme=='fold' else (1,2)
        num=(err*mask).sum(axes,keepdims=True)
        den=mask[None].sum(axes,keepdims=True)
        update=num/np.maximum(den,1)
        D['ey'+str(arm)]=(5+arm+update,2*mask*(err-update))
    D['ate']=tuple(r-l for l,r in zip(D['ey0'],D['ey1']))
    for k,(local,resid) in D.items():
        v=b.estimates[k]
        u=b.cv_targeting.pooled[k]
        pt=local.mean((1,2))
        out=[]
        for mode,e,center in [('cv',v,local),('stack',u,pt[:,None,None]),('repair',v,pt[:,None,None]),('truth',v,dict(ate=1,ey1=6,ey0=5)[k])]:
            c=((resid+w*(local-center))*w.size/w.sum()).reshape(R,-1)
            lo,hi,se=limits(e,pt,c,e is v)
            if mode in ('cv','stack'):
                for l,r in [(e.psi,pt[0]),(e.influence_curve[j.ravel()],c[0]),(e.ci,[lo[0],hi[0]])]:
                    assert np.allclose(l,r,atol=1e-7,rtol=1e-8),(m,scheme,k,mode,l,r,e.std_error,se[0],e.effective_df,e.interval_scale,e.acceleration,e.covariance_rule)
            truth=dict(ate=1,ey1=6,ey0=5)[k]
            out.extend([np.mean((lo<=truth)&(hi>=truth)),np.sqrt(np.mean(se**2))/pt.std()])
        print(m,scheme,k,*np.round(out,5))
if __name__=='__main__':
    start=time.process_time()
    for m in (1,2,3,5,10):
        for scheme in ('pooled','fold'):run(m,scheme)
    print('CPU seconds',time.process_time()-start)
