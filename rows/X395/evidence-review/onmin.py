# exact sums: laws where the switch is on in over half of the mass; reference t at m-2 df
import numpy as np,pandas as pd
from grid2 import parts,Kf
from scipy.stats import t
o=[]
for m,N in [(25,475),(40,360),(50,450),(50,3950),(100,900),(100,7900),(100,100),(200,200)]:
  for p1 in np.r_[.5:.9:.05,.9:.985:.01]:
    for p0 in (.3,.5,.7,.8,.9,.95,.98,.99):
      if min(m*(1-p1),N*(1-p0))<3: continue
      e,s,a,v1,v0,w=parts(m,N,p1,p0);w=w/w.sum();T=np.log(p1/p0);on=2*abs(a)>s;x=np.where(on,a*Kf,0);q=t.ppf(.975,m-2)
      f=lambda x:(w*((e-s*(q+np.maximum(0,-x))<=T)&(e+s*(q+np.maximum(0,x))>=T))).sum()
      o.append((m,N,round(p1,3),p0,(w*on).sum(),f(0*x),f(x)))
d=pd.DataFrame(o,columns="m N p1 p0 on old new".split())
for n,g in(("on>.5",d[d.on>.5]),("on<=.5",d[d.on<=.5])): print(n,len(g),"old min",g.old.min().round(4),"new min",g.new.min().round(4),"new<.94:",(g.new<.94).sum()); print(g.nsmallest(4,"new").round(4).to_string())
