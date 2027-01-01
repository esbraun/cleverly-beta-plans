"""Tilted replacement. Import replay first, use the review's solve taps."""
import replay as r
import targeted as tr
import numpy as np
import pandas as pd
from math import fsum,ulp
from unittest.mock import patch
from dataclasses import replace
from scipy.special import expit,logit
from cleverly.inference.influence import apply_leverage
import sys,time,warnings

r.results.attributable=r.attr
tr.T_._with_arm_components=tr.comp0
tr.BASE.natural_course_mean=tr.T_.natural_course_mean=tr.mean0
H=r.fix.H
stats=[]

def new(e,a,n,B,O,**kw):
    x=r.attr(e,a,n,B,O,**kw)
    if n.tilt is None or x._contrast is None: return x
    paf=e.scale=='fraction'
    b,c=(-1/O,B/O**2) if paf else (-1.,1.)
    p=a.population
    node=p.nodes[0]
    A=node.taken
    ref=int(np.argmax(a.chances[0][0]))
    I=np.arange(len(A)),A
    (qa,pa),(qn,pn)=tr.SEEN['arm'],tr.SEEN['nat']
    pb,po=pa[:,ref],pn[I]
    F=tr.M(qa[:,ref],pb,n.tilt[ref])
    D=tr.M(qn[I],po,n.tilt[A])
    w=p.weights
    W=w.sum()
    u=w/W
    gap=max(abs(u@F-B),abs(u@D-O))
    assert gap<1e-10
    total=0.
    poles=0
    z=H.reference_quantile(e.alpha)
    for j,G in enumerate(n.chances[0].T):
        J=a.chances[0][:,j]
        K=A==j
        k=n.kappa[:,j]
        P=n.response[:,j]
        t=n.tilt[j]
        h=w*abs(b*J+c*G)
        use=h>0
        if not use.any(): continue
        L=w*k*b*J/node.bounded[:,j]
        V=w*k*c/P
        f=K&np.isfinite(p.outcome)
        y=np.where(f,p.outcome,np.nan)[use]
        credit=(((L*a.residuals[0]+V*n.residuals[0])[f]/W)**2).sum()
        with np.errstate(divide='ignore',invalid='ignore'):
            raw=h*k/np.where(G>0,node.raw[:,j],1.)
        U=a.predictions[0][:,j]
        best=0.
        for order,v in ((abs(L+V),None),(raw,None),(-U,0),(U,1)):
            args=order[use],(h*k)[use],y,e.alpha,v
            best=max(best,H._reach(*args)/W,H._reach(*args,exact=(h[use],P[use],t))/W)
            idx,end,seen,q=r.fix.cuts(order[use],y,e.alpha,v)
            if not len(end): continue
            at=np.flatnonzero(use)[idx]
            def parts(m,Z,R):
                return [np.cumsum((u*m*d)[at],dtype=np.longdouble)[end].astype(float)
                        for d in (Z,R,1-R)]
            cb,l,g=parts(J,F,pb)
            co,m,s=parts(K,D,po)
            for side in (0,1):
                for i in np.flatnonzero(np.isnan(seen)|(seen==side)):
                    T=q[i] if not side else 1-q[i]
                    X=T if T in (0,1) or not t else expit(logit(T)+t)
                    ab=T*l[i]+X*g[i]
                    ao=T*m[i]+X*s[i]
                    B1=min(1.,max(0.,fsum((B,-cb[i],ab))))
                    O1=fsum((O,-co[i],ao))
                    if paf and O1<=8*ulp(max(O,co[i],ao)):
                        poles+=1
                        continue
                    d=abs(B/O-B1/O1) if paf else abs((O1-B1)-(O-B))
                    if np.isfinite(d) and d<=np.sqrt(np.finfo(float).max)*z:
                        best=max(best,d)
        total+=max(0.,(best/z)**2-credit)
    assert total+1e-10>=x._contrast.exact
    stats.append((gap,poles))
    return replace(x,_contrast=replace(x._contrast,bound=total,exact=0.))

def trial(f,grid,**kw):
    with patch.object(r.results,'attributable',new):
        return r.c.missingness_tilt(f,grid,**kw).to_frame()

laws='ref_p2 ratio_p2 ratio_p1 ratio_m1 few extrap'.split()
attacks=dict(fold5=('ref_p2',2,5),fold7=('extrap',2,7),shrink=('ref_p2',2,0),
             weights=('ratio_p2',2,0),arms=('ref_p2',[2,-2],0),negative=('few',-2,0),
             high=('ratio_p2',3,0),higher=('ref_p2',4,0),low=('ratio_m1',-4,0),
             ordinary=('ordinary',2,0))

def codes(e):
    return '+'.join(sorted(set(c.code for c in getattr(e,'cautions',())))) or '-'

def one(name,i):
    review=name.startswith('check_')
    name=name.removeprefix('check_')
    law,t,k=attacks[name] if name in attacks else (name,None,0)
    extra=law=='extrap'
    l=dict(r.pole.LAWS[law],t=2) if extra else r.c.L[law]
    if t is None: t=l['t']
    keys=([399,80441,list(attacks).index(name),i] if name in attacks else
          [424,5501,list(r.pole.LAWS).index(name),i] if extra else [399,77001,r.c.SEED[name],i])
    if review: keys=[399,77003,sorted(tr.LAWS).index(name),i]
    rng=np.random.default_rng(keys)
    w=rng.choice(2,2000,p=l['pw'])
    g=np.array(l['g'])
    a=rng.binomial(1,g[w])
    Q,P=map(np.array,(l['q'],l['pi']))
    d=rng.binomial(1,P[a,w])
    y=np.where(d,rng.binomial(1,Q[a,w]),np.nan)
    frame=pd.DataFrame(dict(A=a,R=d,Y=y,W=w))
    focus=(w==1)&(a==int(law!='ref_p2'))&(d==1)
    kw={}
    if name=='weights':
        frame['V']=rng.choice([0.,.4,1.,3.],len(w))
        kw['weights']='V'
        focus&=frame.V.to_numpy()>0
    grid=[float(t)] if np.ndim(t)==0 else [1.]
    opt={} if np.ndim(t)==0 else dict(arm_gamma=dict(enumerate(t)))
    M=tr.M(Q,P,np.broadcast_to(t,2)[:,None])
    B=M[0]@l['pw']
    O=((1-g)*M[0]+g*M[1])@l['pw']
    truth=dict(par=O-B,paf=1-B/O)
    if not opt: np.testing.assert_allclose(list(truth.values()),[r.c.means(dict(l,t=t))[j] for j in truth])
    o=r.c.ix()
    if name=='shrink': o.steps[-1][1].C=.015
    stats.clear()
    rows=[]
    def capture(e,arm,n,b,h,**kw):
        x=r.attr(e,arm,n,b,h,**kw)
        old=r.revised(e,arm,n,b,h,**kw)
        z=new(e,arm,n,b,h,**kw)
        if review and e.name=='paf':
            for label,v in [('init',old),('targ',z)]:
                np.testing.assert_allclose(v._contrast.bound,tr.bound(arm,n,e.alpha,b,h,label),
                                           atol=1e-10,rtol=1e-9)
        lev=f[e.name].leverage
        def adjust(v):
            return apply_leverage(v,lev) if lev is not None else v
        sl,sh=adjust(x).ci
        l,u=adjust(old).ci
        v=adjust(z)
        low,high=v.ci
        T=truth[e.name]
        rows.append(dict(i=i,target=e.name,m=focus.sum(),ev=y[focus].sum(),psi=e.psi,truth=T,
            slope=sl<=T<=sh,sw=sh-sl,old=l<=T<=u,ow=u-l,hit=low<=T<=high,lo=low,hi=high,
            width=high-low,source=codes(f[e.name]),internal=codes(v),gap=stats[-1][0],pole=stats[-1][1]))
        return x
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        f=r.c.TMLE(outcome_learner=o,treatment_learner=r.c.lr(),missingness_learner=r.c.ix(),
            cross_fit=bool(k),n_folds=k or 5,simultaneous=False,random_state=1 if extra else i,
            estimands=('par','paf')).fit(frame,delta='R',outcome='Y',treatment='A',covariates=['W'],**kw).single()
        with patch.object(r.results,'attributable',capture):
            base=r.c.missingness_tilt(f,grid,**opt).to_frame().set_index('estimand')
        assert len(rows)==2
        if i<5: check=trial(f,grid,**opt).set_index('estimand')
        for row in rows:
            a=base.loc[row['target']]
            row['hide']=a.interval_status=='few_responders'
            assert a.psi==row['psi']
            if not row['hide']: assert abs(a.ci_upper-a.ci_lower-row['sw'])<1e-8
            if i<5:
                v=check.loc[row['target']]
                np.testing.assert_allclose([v.ci_lower,v.ci_upper],[row['lo'],row['hi']],atol=1e-10)
    return rows

if __name__=='__main__':
    start=time.process_time()
    for arg in sys.argv[1:]:
        name,n=arg.split(':')
        rows=[]
        for i in range(int(n)):
            rows.extend(one(name,i))
            if i%100==99: print(name,i+1,time.process_time()-start,flush=True)
        pd.DataFrame(rows).to_csv('four-'+name+'.csv',index=False)
