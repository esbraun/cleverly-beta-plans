import pandas as pd,glob
d=pd.concat([pd.read_pickle(f) for f in glob.glob('/tmp/census/sp4_?.pkl')]); print(len(d))
f=lambda q:f"{q.rejected.mean():.4f} ({len(q)})"
print("all",f(d),"Rmin<.95",f(d[d.Rmin<.95]),">=.95",f(d[d.Rmin>=.95])); print("raw0",f(d[d.raw0]),"old withheld",d.old.mean())
print(d.groupby(pd.cut(d.Rmin,[-1,.5,.6,.7,.8,.9,.95,1.1])).rejected.agg(['mean','size']))
print("est sd",d.estimate.std(),"mean se",(d.std_error**2).mean()**.5, "bias",d.estimate.mean())
for l,q in (("lo",d[d.Rmin<.95]),("hi",d[d.Rmin>=.95])): print(l,q.estimate.std(),(q.std_error**2).mean()**.5,q.estimate.mean())
