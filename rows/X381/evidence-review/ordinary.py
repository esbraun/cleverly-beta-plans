from both import *
from collections import Counter
c=Counter()
for seed in range(20):
 d=frame(pattern(240,0.,1.),seed=seed)
 calls=versions(d,"log_ratio",cross_fit=True,n_folds=3)
 w=d.W.to_numpy()
 for v in (.25,.02,.002,.0002):
  s=.15+v*w
  out=[]
  for call in calls:
   try:
    a=call(S=s)
    out.append((a.status,a.span["rank"],a[B].psi*v,a[B].plugin_std_error*v))
   except Exception as err:out.append((type(err).__name__,0,0,1))
  x,y=out
  if x[0]=="supported":
   c[v,"old"]+=1
   if y[0]!="supported" or abs(x[2]-y[2])>1e-6*x[3]:
    c[v,y[0]]+=1
    if c[v,y[0]]<=2:print(seed,v,x,y,flush=True)
print(c)
