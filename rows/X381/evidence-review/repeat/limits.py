from sweep import *
import pandas as pd
orig=ec._log_ratio_numerators
def fix(scores,b):
 t,r=orig(scores,b);s,z=[a.raw for a in scores];h=s-z
 t[:,5]=ec._softplus_change(-z,-h)/np.max(abs(h))
 r[:,5]=ec._softplus_change(z,h)/np.max(abs(h))
 return t,r
df=pd.read_csv("scratch/wins.csv")
out=[]
for (n,i),g in df.groupby(["n","i"]):
 d=frame(pattern(n,0.,1.),seed=i)
 run=hold(d.assign(S=.15+.25*d.W),"log_ratio",**(dict(cross_fit=True,n_folds=3) if n==240 else {}))
 for name,s,z in designs(d,np.random.default_rng(1000+i)):
  if name not in set(g.name):continue
  row=g[g.name==name].iloc[0]
  for mode in ["trial","fix"]:
   if mode=="fix" and not name.startswith("noise"):continue
   ec._log_ratio_numerators=orig if mode=="trial" else fix
   try:
    a=run(s,z);p=list(a.rows())[-1][-1]
    lo,hi=p.ci
    out.append([name,mode,n,i,a.status==a.compared.status=="supported",lo<=row.truth<=hi,p.std_error/row.sd,lo,hi,(p.psi-row.oracle)/row.sd])
   except Exception as exc:print(n,i,name,mode,str(exc)[:55])
o=pd.DataFrame(out,columns="name mode n i ok hit ratio lo hi gap".split())
o.to_csv("scratch/check.csv",index=False,lineterminator="\n")
for k,g in [("all trial",o[o["mode"]=="trial"]),*o.groupby(["mode","name"])]:
 print(k,len(g),g.ok.sum(),g.hit.sum(),np.round(np.percentile(g.ratio,[0,50,100]),4))

