"""Own one-step small-bound visit-two blip on the discrete H law (C6, C7, N2, E2), cell means, two folds."""
import numpy as np,sys,time
from tests.studies import _msm_cumulative_bound_law as law
def cm(key,y,t,K):
    n=np.bincount(key[t],minlength=K); s=np.bincount(key[t],y[t],minlength=K); g=y[t].mean(); return np.where(n>0,s/np.maximum(n,1),g)[key]
def fit(fr,rng,bound=1e-6):
    n=len(fr);w=fr.W.values;A=fr.A1.values;C=fr.C1.values==1;L=np.nan_to_num(fr.L2.values).astype(int);B=np.nan_to_num(fr.A2.values).astype(int);Y=np.nan_to_num(fr.Y.values)
    k1=(w+1)*2+A;k2=k1*2+L;fold=rng.permutation(n)%2;r=np.zeros(n);g=np.zeros(n);q=np.zeros((2,n));X=np.column_stack([np.ones(n),w])
    for v in(0,1):
        t=fold!=v;e=~t;r[e]=cm(k1,C*1.,t,6)[e];g[e]=cm(k2,B*1.,t&C,12)[e]
        for b in(0,1): q[b,e]=cm(k2,Y,t&C&(B==b),12)[e]
    k=1/np.maximum(r,bound);U=np.zeros((2,n));lo=lambda x:np.log(x/(1-x));q=np.clip(q,1e-4,1-1e-4)
    for b in(0,1):
        gb=g if b else 1-g;z=C&(B==b);h=k/gb;e=np.zeros(2)
        for _ in range(10):
            p=1/(1+np.exp(-(lo(q[b][z])+X[z]@e)));e+=np.linalg.solve(X[z].T@((h[z]*p*(1-p))[:,None]*X[z]),X[z].T@(h[z]*(Y[z]-p)))
        q[b]=1/(1+np.exp(-(lo(q[b])+X@e)));U[b]=z/gb*(Y-q[b])
    d=q[1]-q[0];m=np.zeros(n)
    for v in(0,1): t=fold!=v;m[~t]=cm(k1,d,t&C,6)[~t]
    f=m+C*k*(d+U[1]-U[0]-m);G=np.linalg.inv(X.T@X/n);b=G@(X*f[:,None]).mean(0);D=(X*(f-X@b)[:,None])@G
    return np.r_[b,np.sqrt(D.var(0,ddof=1)/n)]
if __name__=="__main__":
    for key in("C6","C7","N2"):
        for i in range(2):
            fr=law.draw(key,np.random.default_rng([8,i]));f=law.fit(key,fr,1e-6,1,1);v=[x for a,x in f.items() if a.startswith("blip_projection[A2")]
            print(key,[round(x.psi,5) for x in v],[round(x.plugin_std_error,5) for x in v],fit(fr,np.random.default_rng(i)).round(5))
    for key in("C6","C7","N2"):
        T=np.array(list(law.truth(key).values()));r=[]
        for i in range(8000):
            g=np.random.default_rng([18,i]);r.append(fit(law.draw(key,g),g))
        r=np.array(r);print(key,len(r),"cov int,W",(abs(r[:,:2]-T)<=1.96*r[:,2:]).mean(0),"ratio",np.sqrt((r[:,2:]**2).mean(0))/r[:,:2].std(0),flush=True)
