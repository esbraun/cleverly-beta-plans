from both import *
for i in range(5):
 d=frame(pattern(600,0.,1.),seed=i)
 d.loc[d.index>=300,'wt']=0
 s=.15+.25*d.W
 for v in (1e-6,2e-6,4e-6,8e-6):
  out=[]
  for j in (s[:300].idxmin(),(s[:300]-.15).abs().idxmin()):
   d1=d.loc[[j]+[k for k in d.index if k!=j]].reset_index(drop=True)
   x=.15+.25*d1.W
   fn=versions(d1,"log_ratio",weights="wt")[1]
   try:
    a=fn(S=x,Z=x+v)
    out.append((a.span['rank'],round(a[B].psi,6)))
   except Exception as err: out.append(type(err).__name__)
  if out[0]!=out[1]:print(i,v,out,flush=True)
