import sys,json,warnings,numpy as np,pandas as pd
sys.path.insert(0,sys.argv[1]+'/src'); sys.path.insert(0,sys.argv[1])
import cleverly; assert cleverly.__file__.startswith(sys.argv[1]),cleverly.__file__
warnings.simplefilter('ignore')
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.dummy import DummyClassifier
from cleverly import CausalStudy,PointTreatment
from cleverly import ConditionalContrast
from cleverly.effect_curves import *
import cleverly as c
from cleverly.bases import Modifiers
def go(d,scale='difference',**k):
    decl={x:k.pop(x) for x in ('cluster','weights','missingness') if x in k}
    s=CausalStudy(d,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W','S'),**decl))
    o=dict(computed_from=['S'],score_kind='external',scale=scale,compare='Z',compare_computed_from=['W'],outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0)
    try:
        r=s.identify(ConditionalContrast(Modifiers(['S']))).assess_score('S',**(o|k))
        return [r.status,r.span['rank'],r.span['columns']]+[repr((n,v.psi,v.plugin_std_error,v.supplies_inference)) for *n,v in r.rows()]
    except Exception as e: return [type(e).__name__,str(e)]
out={}
for seed in range(12):
    rng=np.random.default_rng(seed); n=600
    w=rng.normal(size=n); a=rng.integers(0,2,n).astype(float); s=rng.choice([0.,1.],n) if seed%2 else rng.uniform(size=n)
    d=pd.DataFrame(dict(W=w,A=a,S=s,Y=.5*w+a*(s+.2)+rng.normal(size=n),psu=np.arange(n)//10,wt=rng.uniform(.5,2,n)))
    for zn,z in dict(minus=-s,lin=.3*s+.1,near=s+1e-10*w,near2=s+1e-7*w,far=w).items():
        for scale in ('difference','log_ratio'):
            dd=d.assign(Z=z)
            if scale=='log_ratio': dd['Y']=(dd.Y>0).astype(float)
            for cn,k in dict(iid={},cl=dict(cluster='psu',weights='wt')).items(): out[f'{seed}/{zn}/{scale}/{cn}']=go(dd,scale,**k)
    one=d.head(30); dd=pd.concat([one]*40,ignore_index=True).assign(psu=np.repeat(np.arange(40),30)); dd['Z']=-dd.S
    out[f'same/{seed}']=go(dd,cluster='psu')
eps=2**-52; g=5*2.**-27
h,a,b,r=np.tile(np.indices((2,2,2,2)).reshape(4,-1),1600).astype(float); b=(2*b-1)*(1-h); r=2*r-1
tau=np.where(h,-.5,b*.5); p=.5+(2*a-1)*tau/2
y=(((np.arange(h.size)//16)%2*2+(r>0))<4*p).astype(float); s=-.5*h
D=DummyClassifier(strategy='uniform')
out['sign']=go(pd.DataFrame(dict(S=s,Z=s+g*h+7.5*eps*b,W=b,A=a,Y=y,psu=np.arange(h.size)//32)),cluster='psu',cross_fit=True,n_folds=10,random_state=381,treatment_learner=D,outcome_learner=D)
json.dump(out,open(sys.argv[2],'w'))
