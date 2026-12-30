import numpy as np,json
a,b=([json.loads(x) for x in open("scratch/"+tag+".jsonl")] for tag in ("old","new"))
rs=[]
for x,y in zip(a,b):
 if x[2].startswith("shift") and x[4] and y[4]:
  p,q=np.array(x[-1]),np.array(y[-1])
  v=abs(p-q)/q[:,1:]
  rs.append([x[4],y[4],x[6],y[6],x[3],y[3],v[:,0].max(),v[:,1].max(),x[0],x[1],x[2],v[:,0].argmax()])
import pandas as pd
df=pd.DataFrame(rs,columns="old new a b supp st psi se n i name param".split())
for k,g in df.groupby(["old","new","a","b"]):
 print(k,len(g),sum(g.psi>1e-6),sum(g.se>1e-6),g.psi.max(),g.se.max(),sum(g.supp&~g.st))
 print(g.nlargest(1,"psi").values)
for i in [22,165]:
 for l in (a,b):print(next(x for x in l if x[:3]==[240,i,"binary+noise 1e-8"]))
