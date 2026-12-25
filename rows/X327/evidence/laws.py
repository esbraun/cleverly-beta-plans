import numpy as np, pandas as pd, warnings
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
N=2000
def states(): return np.array([(w,a,b) for w in (0,1) for a in (0,1) for b in (0,1)])
def draw(rng,K,rare,kind,base=.3,scale=1.,wsd=0.,n=N,noise='normal'):
    s=states(); w,a,b=s.T; m=.5*np.where(a==1,.25+.5*w,.75-.5*w)*np.where(a==1,(b!=rare),.5)
    hit=(s[:,1]==1)&(s[:,2]==rare); mh=.5*(.25+.5*w)*hit
    ch=rng.permutation(np.r_[rng.choice(8,K,p=mh/mh.sum()),rng.choice(8,n-K,p=m/m.sum())])
    w,a,b=s[ch].T
    if kind=='bin':
        q=base+scale*(.1*w+.1*a+b*(.1+.15*a)); y=(rng.random(n)<q)*1.; l2=w+a+rng.normal(size=n)
        tr=dict(first=.1*scale,second=.1*scale,modifier=.15*scale,contrast=.35*scale)
    else:
        l2=w+a+rng.normal(size=n)
        e=rng.normal(size=n) if noise=='normal' else rng.exponential(size=n)-1
        y=w+l2+a+(.5+.7*a)*b+e; tr=dict(first=2.,second=.5,modifier=.7,contrast=3.2)
    f=pd.DataFrame(dict(W=w,A1=a.astype(int),L2=l2,A2=b.astype(int),Y=y))
    if wsd: f['weight']=rng.lognormal(0,wsd,n)
    return f,tr
NAMES=dict(first="blip[A1:1:intercept]",second="blip[A2:1:intercept]",modifier="blip[A2:1:A1]",contrast="ate_regimen[a vs n]",level_a="ey_regimen[a]",level_n="ey_reference")
def fit(f,kind,seed,folds=5,ol=None):
    m=StructuralNestedMean({'a':1,'n':0},reference='n',blip_features={1:[],2:['A1']},n_folds=folds,random_state=seed,simultaneous=False,
      outcome_learner=ol or GLM(family='binomial' if kind=='bin' else 'gaussian'),treatment_learner=GLM(family='binomial'))
    return m.fit(f,outcome='Y',treatment=['A1','A2'],baseline=['W'],time_varying=[[],['L2']],family='binomial' if kind=='bin' else 'gaussian',**({'weights':'weight'} if 'weight' in f else {}))
