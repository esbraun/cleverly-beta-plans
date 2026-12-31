from common import *
from types import SimpleNamespace as Box
n=10**6
s,a,b,r=np.tile(np.indices((2,2,2,2)).reshape(4,-1),n//16).astype(float)
b=(2*b-1)*(1-s)
y=.5+.15*(2*a-1)*b+(2*r-1)*np.where(s,.00005,.05)
y[9]+=1e-5
w=np.where(s,1.,1000.)
w/=w.mean()
data=Box(weights=w,cluster=np.arange(n)//10000,is_weighted=True,replicates=None)
p=Box(weight_t=2*a,weight_r=2*(1-a),y=y,q_t=.5,q_r=.5)
def capture(f,event,v):
 if event=='return' and f.f_code is ec._pair_lost.__code__:
  print('SE/eps',f.f_locals['own']/np.finfo(float).eps,end=' ')
for scale in SCALES:
 x=np.column_stack([np.ones(n),2*s-1])
 if scale=='difference':p.numerators_t,p.numerators_r=x,-x
 else:
  o=np.zeros_like(x)
  p.numerators_t,p.numerators_r=np.hstack([x,o]),np.hstack([o,x])
 for e in (11,12,13,14,15):
  g=(1+10.**-e)-1
  z=s*(1+g)+g*(4.43e-13 if scale=='difference' else 4.88e-13)*b
  gap=s-z
  if scale=='difference': t,u,plug=-2*gap,2*gap,gap*(s+z)
  else:
   t,u=ec._softplus_change(-z,-gap),ec._softplus_change(z,gap)
   plug=.5*(t+u)
  c=w*(plug-np.average(plug,weights=w)+(y-.5)*(p.weight_t*t+p.weight_r*u))
  args=(data,p,w,ec._PairLoading((t,u),plug,max(abs(c))),c)
  sys.setprofile(capture)
  print(scale,e,ec._pair_lost(*args))
  sys.setprofile(None)


