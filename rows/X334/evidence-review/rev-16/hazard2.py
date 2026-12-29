# h.csv from evidence/flag_probe.py run scratch/h.csv hazard/multinode/2000 240 80000
import numpy as np,pandas as pd
from scipy.stats import beta,binom
d=pd.read_csv('scratch/h.csv')
assert len(d)==2160
flags=[]
for label in ['rule','policy']:
    x=d[d.name.str.contains(label+' vs never @ t=3')].reset_index(drop=True)
    err=x.estimate-x.truth;sd=err.std();f=x.se_built/x.se
    u=f<=1.3000000013;flags.append(~u);A=np.where(u,1,f)
    print('actual supported among retained',sum(u & x.label.eq('supported')));y=err[u];s=x.se[u];r=abs(err)/x.se
    print(label,len(x),'retained',u.sum(),'flag,near,shift,SE/SD,SE/RMSE,below,above')
    print(np.round([1-u.mean(),(abs(f-1.3)<.01).mean(),y.mean()/sd,s.mean()/y.std(),s.mean()/np.sqrt((y*y).mean()),x.low[u].mean(),x.high[u].mean()],4))
    v=u & x.label.eq('supported');smooth=1+(f-1)*np.clip((f-1.1)/.4,0,1)
    print('supported shift,below,above,coverage, smooth SE/SD all',np.round([err[v].mean()/sd,x.low[v].mean(),x.high[v].mean(),x.bare[v].mean(),(smooth*x.se).mean()/sd],4))
    print('A,15,normal,B,U, A SE/SD,15 SE/SD,B SE/SD, A length/Wald')
    print(np.round([np.where(u,x.bare,x.built).mean(),x.built.mean(),(r<=1.959964).mean(),x.bare.mean(),x.bare[u].mean(),(x.se*A).mean()/sd,x.se_built.mean()/sd,x.se.mean()/sd,(x.length*A/(3.919928*x.se)).mean()],4))
    print('closest each side rep,factor,bare length,A length')
    for side in [u,~u]:
        j=abs(f[side]-1.3).idxmin()
        print(x.rep[j],round(f[j],6),round(x.length[j],6),round(x.length[j]*A[j],6))
print('mixed, either',np.mean(flags[0]!=flags[1]),np.mean(flags[0]|flags[1]))
lo=lambda k,n:beta.ppf(.005,k,n-k+1)
for k,n in [(14820,15600),(15288,15600),(5460,5850),(2106,2250)]:
    print(k,n,round(lo(k,n),5))
for n in [400,888,1344,5772,15600]:
    k=next(k for k in range(int(.92*n),n+1) if lo(k,n)>=.92)
    print(n,k,'power at .959, .95, .94',np.round(binom.sf(k-1,n,[.959,.95,.94]),6))
print('primary pass averaging random count')
u=np.arange(400,1350);k=binom.ppf(.995,u,.92)+1
print(sum(binom.pmf(u,2400,.37)*binom.sf(k-1,u,.959)))
