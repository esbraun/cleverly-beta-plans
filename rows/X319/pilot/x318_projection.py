import warnings,sys,numpy as np,pandas as pd
from cleverly.estimators import TMLE
from cleverly.learners import GLM
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
rng=np.random.default_rng([3181,int(sys.argv[1])]); warnings.simplefilter('ignore')
J,m=200,10;n=J*m;out=[]
kind=sys.argv[2]; reps=int(sys.argv[3])
for r in range(reps):
    c=np.repeat(np.arange(J),m); W=rng.normal(size=n); u=.5*rng.normal(size=J)[c]
    if kind=='att':  # 8 treated rows
        A=np.zeros(n,int); A[rng.permutation(n)[:8]]=1; V=None
    else:
        V=np.zeros(n,int); V[rng.permutation(n)[:12]]=1; A=rng.integers(0,2,n)
    Y=W+A+u+rng.normal(size=n)+(0 if V is None else V*(1+.5*A))
    d=pd.DataFrame(dict(Y=Y,A=A,W=W,id=c));
    if V is not None: d['V']=V
    try:
        if kind=='att': f=TMLE(estimands=('ate','att'),outcome_learner=GLM(),treatment_learner=GLM(),cross_fit=False,random_state=1).fit(d,outcome='Y',treatment='A',covariates=['W'],id='id').single()
        else: f=TMLE(effect_modification=EffectModification(Linear(['V']),Modifiers(['V']),'difference'),outcome_learner=GLM(),treatment_learner=GLM(),cross_fit=False,random_state=1).fit(d,outcome='Y',treatment='A',covariates=['W','V'],id='id').single()
    except Exception as e:
        if r==0: raise
        continue
    for k,e in f.estimates.items():
        try: out.append((k,e.psi,float(e.variance)**.5,e.reference_df,str(e.inference),*e.ci))
        except Exception as x: out.append((k,e.psi,np.nan,None,str(e.inference),np.nan,np.nan))
D=pd.DataFrame(out,columns='k psi se df st lo hi'.split())
tr={'cate_projection[(intercept)]':1.0,'cate_projection[V]':.5}
for k,g in D.groupby('k'):
    t=tr.get(k,g.psi.mean()); print(kind,k,len(g),'truth',round(t,3),'cov',round(((g.lo<=t)&(g.hi>=t)).mean(),4),'rms se/sd',round(np.sqrt((g.se**2).mean())/g.psi.std(),3),'df',g.df.dropna().unique()[:3] if False else g['df'].isna().mean(), g.st.value_counts().to_dict())
