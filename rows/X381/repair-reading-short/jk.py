from common import *
from common import _jk1
s,a,b,r=balanced(40)
d=pd.DataFrame(dict(Y=.5+.05*r,A=a,W=b,S=s,Z=-s,wt=1.))
reps=pd.DataFrame(_jk1(np.arange(len(s))//64),columns=list('abcdefghij'))
d=pd.concat([d,reps],axis=1)
raw=ec._pair_lost
def spy(*args):
 v=raw(*args)
 print('loss',v)
 return v
ec._pair_lost=spy
for scale in SCALES:
 try:
  q=assess(d,scale,weights='wt',replicates=ReplicateDesign(tuple(reps),'JK1'),q_bounds=(0.,1.))
  print(scale,q.span,q.status)
 except Exception as e:print(scale,type(e).__name__,str(e)[:200])
