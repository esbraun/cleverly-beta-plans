"""Independent unequal-fold check. Units overlap, and the second fold reverses the score."""
from dataclasses import replace
from math import log, sqrt
from statistics import NormalDist
import numpy as np
from cleverly.inference import _hidden as h
from tests.unit.test_correlated_contrast_interval import _record
z=NormalDist().inv_cdf(.975)
for kind,logit in (("difference",False),("level",False),("level",True)):
 left,right=[],[]
 totals={}
 for block,n in enumerate([8,12]):
  m=n//2
  raw=np.full((n,2),.5)
  raw[:m,1]=0
  units=np.arange(n)
  a=np.array([1]*(n-2)+[0,0])
  y=np.array([np.nan]*m+[0.,1.]*(m//2))
  curve=np.repeat([.5,-.5],m)*(-1)**block
  for i,c in enumerate(curve):
   totals[i]=totals.get(i,0)+c*(2 if kind=="difference" else 1)/(2*n)
  for side,arm in ((left,1),(right,0)):
   r=_record(a,y,float(arm),rows=units+20*block,raw=raw)
   high=(.4,.5)[block] if logit else 1.
   low=.05 if logit else 0.
   pred=np.repeat([high,low],m)
   surface=h._Surface(np.column_stack((pred,pred)),curve if arm else -curve,units,(n,),((high+low)/2,))
   side.append(replace(r,surface=surface,orders=((raw,raw,False),)))
 s=sqrt(sum(v*v for v in totals.values()))
 expected=.25
 for target in [0,1]:
  if logit:
   u=.025+target*.5
   d=.1875*abs(log(3*u/(1-u)))
   moved=s*.1875/(u*(1-u))
  else:
   d=.5*(1-target)
   moved=s
  expected=max(expected,(d+z*moved)**2-(z*s)**2)
 for pooled in [False,True]:
  actual=h._mar_bound(h.fold_record(left),h.fold_record(right),kind,.05,pooled,logit)
  print(kind,logit,pooled,s,expected/z**2,actual)
  np.testing.assert_allclose(actual,expected/z**2,atol=1e-11,rtol=1e-11)
