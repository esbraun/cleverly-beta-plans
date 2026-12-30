from both import *
from collections import Counter
c=Counter()
for seed in range(30):
 d=frame(pattern(240,0.,1.),seed=seed)
 s=.15+.25*d.W.to_numpy()
 calls=versions(d.assign(S=s),"log_ratio",cross_fit=True,n_folds=3)
 for v in (1e-5,1e-6,1e-7,1e-8,.01):
  out=[]
  for call in calls:
   try:
    a=call(S=s,Z=s+v)
    out.append((a.status,a.span["rank"],a[B].psi,a[B].plugin_std_error))
   except Exception as err:out.append((type(err).__name__,0,0,1))
  x,y=out
  if x[0]=="supported":
   c[v,"old"]+=1
   if y[0]!="supported" or abs(x[2]-y[2])>1e-6*x[3]:
    c[v,y[0]]+=1
    if c[v,y[0]]<=2:print(seed,v,x,y,flush=True)
print(c)
