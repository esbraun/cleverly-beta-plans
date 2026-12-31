import os
os.environ["MEANS"]="1"
import visits as v, numpy as np,pandas as pd
def check(K,n,s,p,t,b,d,N):
    def draw(r):
        x=r.normal(size=n)
        u=r.binomial(1,s,n)
        data=dict(X=x,S=u)
        G=[]
        a=np.ones(n)
        for j in range(1,K+1):
            if j>1: data[f"L{j}"]=r.binomial(1,.5,n)
            g=np.where((j==t)&(u==1),p,.5)
            G.append(g)
            data[f"A{j}"]=r.binomial(1,g)
            a*=data[f"A{j}"]
        data["Y"]=r.binomial(1,b+d*a*u)
        return pd.DataFrame(data),np.array(G)
    v.C["own"]=dict(draw=draw,K=K,t={0:b,1:b+s*d},grp=True)
    z=pd.DataFrame([x for i in range(N) for x in v.one(("own",i,915))],columns="name key hit h r msg".split())
    for k,tb in z.groupby("key"):
        t0=tb.dropna()
        print(K,n,s,p,t,b,d,k,len(t0),int(t0.hit.sum()),*((len(w),int(w.hit.sum())) for w in [t0[(t0.h>=h)&(t0.r<=a)] for h,a in [(0,.6),(12,1e9),(12,.6),(15,.5)]]),flush=True)
for l in [(2,1500,.07,.06,1,.2,.7),(3,2500,.08,.08,3,.7,-.65),(4,2000,.15,.1,2,.25,.65)]:
    check(*l,120)
