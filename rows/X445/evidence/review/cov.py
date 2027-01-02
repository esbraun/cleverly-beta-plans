import sys
from replay2 import calc,data,hand,_mar_fit,np,warnings,replace
warnings.simplefilter('ignore')
k,n,share=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3])
import pandas as pd
def draw(i):
    r=np.random.default_rng([99441445,int(share*10000),i])
    w=r.binomial(1,share,2000);a=r.binomial(1,.5,2000);f=w*a==1
    m=r.binomial(1,np.where(f,.02,.9));y=r.binomial(1,np.where(f,.9,.05))
    return pd.DataFrame(dict(W=w,A=a,Y=np.where(m,y,np.nan),R=m,Z=np.arange(2000)//4)),int((f*m).sum())
G=[(1,.01),(1,.1),(1,-.1),(1,.3),(.7,.3),(.5,.5),(1,-.5),(1,-.99),(.1,.9)]
Q=np.array([[.05,.05],[.05,.9]]);u=.05+.85*share;b=.05
out=[]
for i in range(k,n,4):
    d,resp=draw(i); f=_mar_fit(d)
    e=f['ey1']; row=[e.ci[0]<=u<=e.ci[1],e.ci[1]-e.ci[0]]
    mar=e._mar
    for g in G:
        g=list(map(float,g));a=hand(f,g);t=g[0]*u+g[1]*b
        A=calc(f,g,Q,d.W.values)
        for v in (0.,A[0],A[2]):
            x=replace(a,_mar=replace(mar,gross=v),_inherited_flag='');row+=[x.ci[0]<=t<=x.ci[1],x.ci[1]-x.ci[0]]
    e=f['ate'];row+=[e.ci[0]<=u-b<=e.ci[1],e.ci[1]-e.ci[0],resp]
    out.append(row)
np.save(f'out{share}_{k}.npy',np.array(out,float))
