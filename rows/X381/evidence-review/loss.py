from both import *
for seed in range(200):
 d=frame(pattern(240,0.,1.),seed=seed)
 d=d.assign(S=.15+.25*d.W,Z=.08+.22*d.W**2+.02*d.S)
 old,trial=versions(d,"log_ratio",cross_fit=True,n_folds=3)
 def check(fn,u):
  try:
   a=fn(S=d.S*u,Z=d.Z/u)
   return (a.status,int(a.span['reduced']),sum(e.supplies_inference for _,_,e in a.rows()))
  except Exception as err:return type(err).__name__
 x=check(trial,1)
 for u in (.01,.1,10,100):
  y=check(trial,u)
  if isinstance(y,str) or x[0]=="supported" and y[0]!="supported":
   print(seed,u,x,y,check(old,1),check(old,u),flush=True)
