"""Tilted replacement on review laws. Run in scratch with probes on PYTHONPATH."""
import sys,time,warnings
from pathlib import Path
from dataclasses import replace
from unittest.mock import patch
from math import fsum,ulp
import numpy as np
import pandas as pd
from scipy.special import expit,logit
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/x/'independent-plan-review') for x in ('X399','X424')]
import cover as c,fix,pole
from cleverly.inference import results
from cleverly.inference.influence import apply_leverage

attr=results.attributable
poles=[]

def reach(order,y,alpha,value,wb,wo,pi,t,B,O,U):
    idx,k,v,q=fix.cuts(order,y,alpha,value)
    if not len(k): return 0.
    def cum(w):
        return np.cumsum(w[idx],dtype=np.longdouble)[k].astype(float)
    def shift(x):
        return x if t==0 else expit(logit(x)+t)
    def parts(w):
        return cum(w*(pi*U+(1-pi)*shift(U))),cum(w*pi),cum(w*(1-pi))
    b,l,r=parts(wb)
    o,u,w=parts(wo)
    best=0.
    for side in (0,1):
        T=q if side==0 else 1-q
        h=shift(T)
        for j in np.flatnonzero(np.isnan(v)|(v==side)):
            x=T[j]*l[j]+h[j]*r[j]
            z=T[j]*u[j]+h[j]*w[j]
            den=fsum((O,-o[j],z))
            if den<=8*ulp(max(O,o[j],z)):
                poles.append(den)
                continue
            num=min(1.,max(0.,fsum((B,-b[j],x))))
            d=abs(B/O-num/den)
            if np.isfinite(d) and d<=np.sqrt(np.finfo(float).max)*fix.H.reference_quantile(alpha):
                best=max(best,d)
    return best

def revised(e,a,n,B,O,**kw):
    x=attr(e,a,n,B,O,**kw)
    if x._contrast is None or n.tilt is None: return x
    add=x._contrast.exact
    if e.scale=='fraction':
        p=a.population
        b,c0=-1/O,B/O**2
        def columns():
            for j,G in enumerate(n.chances[0].T):
                use=p.weights*abs(b*a.chances[0][:,j]+c0*G)>0
                if use.any():
                    for _ in range(4): yield a.predictions[0][use,j]
        it=columns()
        def use(*args):
            return reach(*args[:-2],B,O,next(it))
        with patch.object(fix,'ratio_reach',use):
            add=fix.ratio_variance(a,n,e.alpha,(b,c0))[0]
        assert next(it,None) is None
    assert add+1e-10>=x._contrast.exact
    return replace(x,_contrast=replace(x._contrast,bound=add))

def trial(f,grid):
    with patch.object(fix.H,'withhold_tilt',return_value=False),patch.object(results,'attributable',revised):
        return c.missingness_tilt(f,grid).to_frame()

def one(name,i):
    extra=name=='extrap'
    law=dict(pole.LAWS[name],t=2) if extra else c.L[name]
    truth=c.means(law)
    rng=np.random.default_rng([424,5501,list(pole.LAWS).index(name),i] if extra else [399,77001,c.SEED[name],i])
    w=rng.choice(2,2000,p=law['pw'])
    a=rng.binomial(1,np.array(law['g'])[w])
    pi=np.array(law['pi'])[a,w]
    d=rng.binomial(1,pi)
    y=np.where(d,rng.binomial(1,np.array(law['q'])[a,w]),np.nan)
    frame=pd.DataFrame(dict(A=a,R=d,Y=y,W=w))
    rows=[]
    poles.clear()
    def capture(e,arm,n,B,O,**kw):
        x=attr(e,arm,n,B,O,**kw)
        v=replace(x,_contrast=replace(x._contrast,bound=x._contrast.exact))
        z=revised(e,arm,n,B,O,**kw)
        lev=f[e.name].leverage
        def ci(t):
            return (apply_leverage(t,lev) if lev is not None else t).ci
        lo,hi=ci(v)
        el,eh=ci(z)
        sl,sh=ci(x)
        t=truth[e.name]
        rows.append(dict(i=i,target=e.name,truth=t,psi=e.psi,m=d[pi<.05].sum(),
            ev=np.nansum(y[pi<.05]),lo=lo,hi=hi,elo=el,ehi=eh,old=lo<=t<=hi,ec=el<=t<=eh,
            sc=sl<=t<=sh,swidth=sh-sl,width=eh-el,pole=min(poles,default=1.) if e.name=='paf' else 1.))
        return x
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        f=c.TMLE(outcome_learner=c.ix(),treatment_learner=c.lr(),missingness_learner=c.ix(),
            cross_fit=False,simultaneous=False,random_state=1 if extra else i,estimands=('par','paf')).fit(
            frame,delta='R',outcome='Y',treatment='A',covariates=['W']).single()
        with patch.object(results,'attributable',capture):
            tab=c.missingness_tilt(f,[float(law['t'])]).to_frame().set_index('estimand')
        assert len(rows)==2
        for r in rows:
            a=tab.loc[r['target']]
            r['hide']=a.interval_status=='few_responders'
            assert a.psi==r['psi']
            if not r['hide']: assert abs(a.ci_upper-a.ci_lower-r['swidth'])<1e-8
        if i<10:
            actual=trial(f,[float(law['t'])]).set_index('estimand')
            for r in rows:
                a=actual.loc[r['target']]
                np.testing.assert_allclose([a.ci_lower,a.ci_upper],[r['elo'],r['ehi']],atol=1e-10)
    return rows
def former(order,y,alpha,value,wb,wo,pi,t,B,O,U):
    idx,k,v,q=fix.cuts(order,y,alpha,value)
    best=0.
    for sign in (1,-1):
        ok=np.isnan(v)|(v==(1-sign)/2)
        if not ok.any(): continue
        h=expit(logit(q)+sign*t)
        def move(w):
            return sign*(q*np.cumsum((w*pi)[idx])[k]+h*np.cumsum((w*(1-pi))[idx])[k])
        b=np.clip(B+move(wb),0,1)
        o=O+move(wo)
        poles.extend(o[ok & (o<=0)])
        good=ok & (o>0)
        change=abs(B/O-b[good]/o[good])
        best=max(best,float(np.max(change[np.isfinite(change)],initial=0)))
    return best

if __name__=='__main__':
    if sys.argv[1]=='former':
        reach=former
        sys.argv.pop(1)
    start=time.process_time()
    for arg in sys.argv[1:]:
        name,n=arg.split(':')
        rows=[]
        for i in range(int(n)):
            rows.extend(one(name,i))
            if (i+1)%100==0:
                print(name,i+1,round(time.process_time()-start,2),flush=True)
        d=pd.DataFrame(rows)
        d.to_csv(name+'.csv',index=False)
        for target,x in d.groupby('target'):
            for label,z in [('all',x),('restored',x[x.hide]),('shown',x[~x.hide]),
                            ('empty',x[x.m==0]),('pole',x[x.pole<=0]),('mixed',x[(x.ev>0)&(x.ev<x.m)])]:
                if len(z):
                    print(name,target,label,len(z),z.sc.sum(),z.old.sum(),z.ec.sum(),
                          round(z.width.median(),4),round(z.width.mean()/z.swidth.mean(),4),
                          (z.width>z.swidth+1e-10).sum(),flush=True)
