import numpy as np
from tests.studies import msm_cumulative_bound as s
from collections import Counter
issues=Counter()
ids=[]
for i in range(4000):
 f=s.sample("Rare",i,2)
 w,a,l,b,y=(f[k].to_numpy() for k in ('W','A1','L2','A2','Y'))
 def test(mask,t,key):
  z=w[mask & (t==0)]
  o=w[mask & (t==1)]
  if not len(z) or not len(o): reason='pure'+str(int(not len(z)))
  elif max(z.min(),o.min())>=min(z.max(),o.max()): reason='ordered'
  else: return
  issues[key,reason]+=1
  if key[0]=='Y': ids.append(i)
 test(True,a,('A1',))
 for j in [0,1]:
  for k in [0,1]:
   mask=(a==j)&(l==k)
   test(mask,b,('A2',j,k))
   for h in [0,1]: test(mask&(b==h),y,('Y',j,h,k))
print(issues,ids)
