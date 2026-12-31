"""Rev 4's rule against a plain threshold on the gap. (1) far apart scores with a tiny lost part that carries the error.
(2) scores a constant apart by less than 1e-7 on ordinary data."""
from lib import *
raw=ec._pair_lost
for seed in (1,2,3):
  for size in (1e-11,3e-11):
    rng=np.random.default_rng(seed); s,a,b,r=balanced(80); s=.5*s
    y=.5+(2*a-1)*(.375*s+.15*b)+np.where(s>0,1e-12,.05)*r*rng.uniform(.5,1.5,s.size)
    d=pd.DataFrame(dict(Y=y,A=a,W=b,S=s,Z=.5*s+size*b))
    kw=dict(q_bounds=(0.,1.),treatment_learner=DummyClassifier(strategy='uniform'))
    seen=[]; ec._pair_lost=lambda *x:(seen.append(raw(*x)) or seen[-1]); one=read(d,**kw)
    ec._pair_lost=lambda *x:(0.,0.); plain=read(d,**kw)
    old=ec._difference_columns; ec._difference_columns=lambda x:np.column_stack([old(x)[:,:2],b]); ref=read(d,**kw); ec._difference_columns=old; ec._pair_lost=raw
    print('far seed %d size %g'%(seed,size),'rule:',one[0],['share %.1e ratio %.2g'%x for x in seen],'| plain threshold keeps %s %.4e (%.1e)'%plain[:3],'| direct %.4e (%.1e)'%ref[1:3],'off by %.1f direct SE'%(abs(plain[1]-ref[1])/ref[2]))
