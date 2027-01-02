import pandas as pd,glob
g={}
for f in glob.glob("/tmp/x399/w5/v-*.csv"):
    _,t,v,a=f.split("/")[-1][:-4].split("-"); g.setdefault(t+" "+v,[]).append(pd.read_csv(f))
for k in sorted(g):
    d=pd.concat(g[k]); d.columns="j i k psi se lo hi truth m y status notes marks l0 h0 silent reason rr".split()
    d["h"]=d.truth.between(d.lo,d.hi); x=d[d.k==4]; print(k,"n",len(x),"ey1",round(x.h.mean(),4),"empty",round(x[x.m==0].h.mean(),4),"all",d.groupby("k").h.mean().round(3).tolist(),"med width",round((x.hi-x.lo).median(),5))
