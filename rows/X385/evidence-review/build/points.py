"""Same for one visit: TMLE and AdaptiveIPTW, rules, stochastic, tilt, policy, three arms, missing, strata."""
import sys,warnings,time,collections,numpy as np,pandas as pd; warnings.simplefilter('ignore')
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.interventions import Rule, Static
from cleverly.interventions import *
import cleverly.interventions as I
part=int(sys.argv[1]);T=float(sys.argv[2]);t0=time.time();C=collections.Counter();bad=[];seed=part
S='constant_arm_cell_plugin'
while time.time()-t0<T:
    seed+=10;g=np.random.default_rng(seed);n=int(g.integers(50,120));w,v=g.integers(2,size=(2,n))
    a=g.binomial(1,.35+.3*w); binary=bool(g.integers(2)); p=g.choice([.04,.1])
    y=g.binomial(1,np.where(a==1,p,.4)).astype(float)
    if not binary: y=y*g.integers(1,30,n)*50
    wt=g.integers(0,4,n).astype(float) if g.integers(2) else np.ones(n)
    miss=bool(g.integers(2)); ob=np.ones(n,bool) if not miss else g.random(n)>.1
    d=pd.DataFrame(dict(A=a,W=w,V=v,Y=np.where(ob,y,np.nan),wt=wt)); kw={}
    if miss: d['obs']=ob.astype(int); kw['missingness']='obs'
    strata=bool(g.integers(2))
    est=dict(outcome_learner=LinearRegression() if not binary else LogisticRegression(),treatment_learner=LogisticRegression(),missingness_learner=LogisticRegression(),random_state=0,simultaneous=False,cross_fit=False,estimands=['ey_regime','ate_regime'],interventions=[Static(0),Rule(lambda h:h['W'],'r',rule_kind='known')])
    if strata: kw['strata']='V'
    try: res=TMLE(**est).fit(d,outcome='Y',treatment='A',covariates=['W','V'],weights='wt',**({'delta':'obs'} if miss else {}),**({'strata':'V'} if strata else {})).single()
    except Exception as e: C[type(e).__name__+str(e)[:160]]+=1; continue
    for name,e in res.estimates.items():
        sel=np.ones(n,bool)
        if 'V=' in name: sel=v==int(name.split('V=')[1][0])
        elif strata and 'ey' not in name and 'ate' not in name: continue
        base=(wt>0)&ob&sel
        def hit(f): r=base&f; return any(np.ptp(y[r&(a==k)])==0 for k in (0,1) if (r&(a==k)).any())
        r_=hit(a==w); 
        st=base&(a==0); s_=st.any() and np.ptp(y[st])==0
        if name.startswith('ate'): h=r_ or s_
        elif '[r' in name: h=r_
        else: h=s_
        got=e.inference==S
        C[(binary,miss,'V=' in name,name.split('[')[0],'hit' if h else 'free','withheld' if got else e.inference)]+=1
        if got!=h: bad.append((seed,name,bool(h),e.inference))
for k,q in sorted(C.items(),key=str): print(k,q)
print('disagree',len(bad),bad[:8])
