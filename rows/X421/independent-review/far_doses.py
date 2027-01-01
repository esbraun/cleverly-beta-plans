"""own check: padded with EXTREME excluded doses, against deletion, several routes; plus signature for positive fits"""
import sys,warnings,hashlib; import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE,SDR
from cleverly.data.causal_data import CausalData
from cleverly.estimators.dose_response import DoseResponseTMLE,DoseResponse
lr=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-10)
def draw(seed,n=600):
    r=np.random.default_rng([990421,seed]); w=r.normal(size=n); a=2.5+.5*w+r.normal(size=n)
    b=.3*a+r.normal(size=n)+2; p=1/(1+np.exp(-(-.8+.3*a+.3*w)))
    return pd.DataFrame(dict(Y=r.binomial(1,p),A=a,B=b,W=w,S=(w>0).astype(int),wt=1.+np.arange(n)%2,D=np.where(r.random(n)<.25,0.,a)))
def pad(d,seed):
    e=d.sample(70,random_state=seed).copy(); r=np.random.default_rng(seed)
    e['wt']=0.; e['A']=r.uniform(-9,14,70); e['B']=r.uniform(-9,14,70); e['D']=np.where(r.random(70)<.3,0.,r.uniform(-9,14,70)); e['Y']=1-e.Y
    return pd.concat([d,e],ignore_index=True)
def fit(d,kind):
    o=dict(outcome_learner=lr,treatment_learner=lr,random_state=3,simultaneous=False)
    pol=[Shift(.3,cap=None),Shift(-.2,cap=None)]
    if kind in('L','S','Lc'):
        return (SDR if kind=='S' else LTMLE)({'n':Shift(0.,cap=None),'u':pol[0]},reference='n',pseudo_learner=LinearRegression(),n_folds=1,**(dict(ratio='classifier') if kind=='Lc' else dict(ratio='density')),**o).fit(d,outcome='Y',treatment=['A','B'],baseline=['W'],time_varying=[[],[]],continuous_treatment=['A','B'],weights='wt')
    if kind.startswith('dose'):
        return DoseResponseTMLE(DoseResponse.spanning((1.5,3.5),3,fractions=(.3,)),outcome_learner=lr,treatment_learner=lr,random_state=0,cross_fit=False).fit(d,outcome='Y',treatment='A',covariates=['W','S'] if kind=='doseS' else ['W'],weights='wt',strata=['S'] if kind=='doseS' else None)
    t='A'; kw={}
    route=dict(msm=MSM.linear(doses=(1.5,2.5,3.5))) if kind=='M' else dict(policies=pol,ratio='classifier' if kind=='clf' else 'density')
    data=CausalData.from_frame(d,outcome='Y',treatment=t,covariates=['W'],treatment_kind='continuous',weights='wt',**kw)
    return TMLE(**route,**o,cross_fit=False).fit(data).single()
def sig(f): return hashlib.sha256(b''.join(np.r_[e.psi,e.std_error,e.ci].tobytes()+np.asarray(e.influence_curve).tobytes()+e.support.label.encode()+str(e.inference).encode() for e in f.estimates.values())).hexdigest()[:12]
for kind in 'dose doseS P M clf L S'.split():
  for s in range(3):
    d=draw(s); e=pad(d,s); out=[]
    for x in (d,e):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            try: f=fit(x,kind)
            except Exception as ex: f=ex
        out.append((f,[str(v.message)[:60] for v in w]))
    (f,wf),(g,wg)=out
    if isinstance(f,Exception) or isinstance(g,Exception):
        print(kind,s,*[repr(z)[:230] if isinstance(z,Exception) else 'fits' for z in (f,g)],sep=' | '); continue
    gap=max(abs(a.psi-b.psi)/a.std_error for a,b in zip(f.estimates.values(),g.estimates.values()))
    k,n=len(d),len(e); c=np.sqrt(k*(n-1)/(n*(k-1)))
    se=max(abs(b.std_error*c/a.std_error-1) for a,b in zip(f.estimates.values(),g.estimates.values()))
    print(kind,s,'POS',sig(f),'| PAD gap %.1e se %.1e'%(gap,se),'label/status same',[(a.support.label,a.inference) for a in f.estimates.values()]==[(a.support.label,a.inference) for a in g.estimates.values()],'warn same',wf==wg, 'padsig',sig(g),flush=True)
