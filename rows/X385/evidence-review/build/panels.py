"""Reviewer's own reading of the rule from raw data, against LTMLE/SDR/IPSI statuses."""
import sys,warnings,numpy as np,pandas as pd,time,collections
warnings.simplefilter('ignore')
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import Incremental, Shift
from cleverly.longitudinal import LTMLE, SDR, IPSI, DynamicRegimen
part=int(sys.argv[1]); T=float(sys.argv[2]); t0=time.time(); C=collections.Counter(); bad=[]
seed=part
S='constant_node_plugin'
while time.time()-t0<T:
    seed+=10; g=np.random.default_rng(seed); n=int(g.integers(50,110))
    w,v=g.integers(2,size=(2,n)).astype(float)
    A=g.binomial(1,.35+.3*w); c1=g.random(n)>.08*g.integers(2); 
    L=g.binomial(1,.3+.3*A).astype(float); B=g.binomial(1,.35+.3*L); c2=g.random(n)>.08*g.integers(2)
    kind=['cost','binary','surv'][g.integers(3)]; p=g.choice([.03,.06,.12])
    wt=g.integers(0,4,size=n).astype(float) if g.integers(2) else np.ones(n)
    c2=c2&c1
    d=dict(W=w,V=v,A=A.astype(float),L=L,B=B.astype(float),wt=wt)
    if kind=='surv':
        y1=g.binomial(1,.08,n)
        y2=g.binomial(1,np.where(B==1,p,.3)); 
        L=np.where(c1&(y1==0),L,np.nan); 
        d.update(C1=c1*1.,Y1=np.where(c1,y1,np.nan),L=L,B=np.where(c1&(y1==0),B,np.nan))
        C2=np.where(c1&(y1==0),c2*1.,np.nan) ; d.update(C2=C2,Y2=np.where(c1&(y1==1),1.,np.where(c1&c2,y2,np.nan)))
        d['C2']=np.where(c1&(y1==1),1.,np.where(c1,c2*1.,0.))
        y={1:y1.astype(float),2:y2.astype(float)}; risk={1:c1,2:c1&c2&(y1==0)}
    else:
        val=g.integers(1,20,n)*100. if kind=='cost' else np.ones(n)
        Y=g.binomial(1,np.where(B==1,p,.4))*val
        d.update(C1=c1*1.,L=np.where(c1,L,np.nan),B=np.where(c1,B,np.nan),C2=c2*1.,Y=np.where(c2,Y,np.nan))
        y={2:Y.astype(float)}; risk={2:c2}
    df=pd.DataFrame(d)
    eng=[LTMLE,SDR,IPSI][g.integers(3)] if kind!='surv' else LTMLE
    r1=lambda h:np.asarray(h['W']); r2=lambda h:np.asarray(h['L'])
    if eng is IPSI:
        plans={'a':Incremental(2.),'b':Incremental(1.)}; f={'a':[np.ones(n,bool)]*2,'b':None}
    else:
        plans={'a':DynamicRegimen('a',(r1,r2),rule_kind='known'),'b':DynamicRegimen('b',(1,r2),rule_kind='known'),'c':DynamicRegimen('c',(r1,Shift(0.,cap=None)),rule_kind='known'),'e':(0,0)}
        f={'a':[A==w,B==L],'b':[A==1,B==L],'c':[A==w,np.ones(n,bool)],'e':[A==0,B==0]}
    kw=dict(outcome=['Y1','Y2'] if kind=='surv' else 'Y',treatment=['A','B'],baseline=['W','V'],time_varying=[[],['L']],censoring=['C1','C2'],weights='wt')
    o=dict(n_folds=1,random_state=0,outcome_learner=LinearRegression() if kind=='cost' else LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),simultaneous=False)
    if kind=='cost': o['q_bounds']=(-1.,3000.)
    try: res=eng(plans,**o).fit(df,**kw)
    except Exception as e: C['fit '+type(e).__name__+str(e)[:70]]+=1; continue
    for h,Yh in y.items():
        for lab,fo in f.items():
            hits=whole=False
            if fo is not None:
                rows=risk[h]&(wt>0)&np.logical_and.reduce(fo[:h])
                whole=np.ptp(Yh[rows])==0 if rows.any() else True
                hits=any(np.ptp(Yh[rows&(X==k)])==0 for X in (A,B)[:h] for k in (0,1) if (rows&(X==k)).any())
            names=[k for k in res.estimates if (k.startswith(('ey_reg','risk_reg'))) and ('['+lab in k) and (kind!='surv' or f't={h}]' in k)]
            if len(names)!=1: C['name']+=1; bad.append((seed,list(res.estimates)[:5])); continue
            e=res.estimates[names[0]]
            if whole: C['whole']+=1; continue
            got=e.inference==S; other=e.inference if e.inference not in(S,'influence_curve') else ''
            # an earlier node that is constant has its own status
            C[(kind,eng.__name__,'hit' if hits else 'free','withheld' if got else 'shown '+other)]+=1
            if got!=hits: bad.append((seed,kind,eng.__name__,lab,h,bool(hits),e.inference))
for k,q in sorted(C.items(),key=str): print(k,q)
print('disagree',len(bad),bad[:12])
