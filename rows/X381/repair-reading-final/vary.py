from common import *
from collections import Counter
seen=Counter()
for j,seed in [(41,17),(97,29)]:
 for weight in (1.,37.,2000.):
  s,a,b,r=balanced(j)
  y=.5+.15*(2*a-1)*b+r*np.where(s,.00005,.05)
  y[9]+=1e-11
  g=1+1e-13-1
  d=pd.DataFrame(dict(S=s,A=a,W=b,Y=y,psu=np.arange(s.size)//16,wt=np.where(s,1.,weight)))
  for scale in SCALES:
   for pad in (False,True):
    for kind in ('bias','order'):
     x=d.assign(Z=s*(1+g)+g*(5e-13 if kind=='bias' else .002)/weight*b)
     if kind=='order':x.Y=.5+s*r*.00025
     if pad:x=pd.concat([x,x.assign(wt=0.,Z=1e4,S=-4.)],ignore_index=True)
     for order in (seed,seed+1):
      try:v=assess(x.sample(frac=1,random_state=order).reset_index(drop=True),scale,cluster='psu',weights='wt',q_bounds=(0.,1.)).status
      except DataError as e:v='refused' if 'too close' in str(e) else str(e)[:60]
      seen[kind,scale,v]+=1
      if v!='refused':print(j,weight,pad,order,scale,kind,v)
print(seen)
