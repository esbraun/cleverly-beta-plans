"""Scores with a high level L: Z = S + g*h + k ulps(L) of a sign on the h=0 rows. The paired SE is 0 by balance.
direct = the same fit with the lost direction b added to the span as its own column."""
from lib import *
def go(L,k,g=1e-7,j=40,binary=False,scale='difference',seed=0):
    h,a,b,r=balanced(j)
    u=np.spacing(L) if L else 0
    s=L+.5*h
    z=s+g*h+k*u*b
    if binary: 
        y=np.where(h,(1+r)/2,(1+b*(2*a-1))/2); f=(np.arange(len(y))%32<8)&(r>0); y[f]=1-y[f]
        psu=np.arange(len(y))//32; kw=dict(treatment_learner=DummyClassifier(strategy='uniform'),outcome_learner=DummyClassifier(strategy='uniform'),cross_fit=True,n_folds=10,random_state=381)
    else:
        y=.5+.15*(2*a-1)*b+.05*r; psu=np.arange(len(y))//16
        kw=dict(q_bounds=(0.,1.),treatment_learner=DummyClassifier(strategy='uniform'),outcome_learner=DummyRegressor(strategy='constant',constant=.5),cross_fit=True,n_folds=5,random_state=3)
    d=pd.DataFrame(dict(S=s,Z=z,W=b,A=a,Y=y,psu=psu))
    raw=ec._pair_lost if hasattr(ec,'_pair_lost') else None
    seen=[]
    if raw: ec._pair_lost=lambda *x:(seen.append(raw(*x)) or seen[-1])
    one=read(d,scale,cluster='psu',**kw)
    old=ec._difference_columns
    ec._difference_columns=lambda x:np.column_stack([old(x)[:,:2],b])
    two=read(d,scale,cluster='psu',**kw)
    ec._difference_columns=old
    if raw: ec._pair_lost=raw
    return one,two,seen[:1]
for binary in (False,True):
  for L in (0.,1.,1e2,1e4,1e6,1e8):
    for k in (1,4,8,16,30):
      if L==0 and k>1: continue
      o,w,s=go(L,k,binary=binary)
      print(TREE,'bin' if binary else 'cont','L=%g k=%d'%(L,k),'lost',['%.2g/%.2g'%x for x in s],o[0],'%.6e se %.1e'%o[1:3],'| direct',w[0],'%.6e se %.1e'%w[1:3],'rel %.1e'%(abs(o[1]-w[1])/abs(w[1])))
