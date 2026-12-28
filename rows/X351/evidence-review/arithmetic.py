"""M2: the general fold bound sqrt((n-1)/n sum_k n_k/((n_k-1) min(log n_k,10)^2)). M3: the rank examples, and what the library refuses. M4: the two covariance cuts."""
import numpy as np,prototype as P
r=np.random.default_rng(0)
def ratio(x): return abs(x.mean())*np.sqrt(len(x))/x.std(ddof=1)
for sizes in((60,)*5,(2,98),(20,280),(5,10,15,70),(40,50,60,70,80)):
    w=0.;n=sum(sizes);b=np.minimum(np.log(sizes),10)
    for _ in range(4000):
        x=[]
        for k,bk in zip(sizes,b):
            z=r.normal(size=k);z=(z-z.mean())/z.std(ddof=1)*np.exp(r.normal());x.append(z+z.std(ddof=1)/np.sqrt(k)/bk) # each fold exactly at its limit
        w=max(w,ratio(np.concatenate(x)))
    e=[.5+.4,.5-.4]+[0]*98
    print(sizes,"largest found %.3f plan's %.3f general %.3f"%(w,np.sqrt(len(sizes))/min(np.log(n/len(sizes)),10),np.sqrt((n-1)/n*(np.array(sizes)/(np.array(sizes)-1)/b**2).sum())),"| report's example %.4f"%ratio(np.array(e)) if sizes==(2,98) else "")
v=np.array([0.,1.]*50);H=np.c_[v*0+1,v*1e-11];B=np.array([[1,1],[0,1]])
for X in(H,H@B): print("rank",P.whiten(X,np.ones(100)).shape[1],"rcond of the Gram matrix %.1e"%(1/np.linalg.cond(X.T@X/100)),"(refused below 1e-10)")
X=np.c_[v,2*v];T=P.whiten(X,np.ones(100));A=X.T@X/100;s=X.T@r.normal(size=100)/100
print("singular block: fitted change equal %.1e, s'A+s equal %.1e, matrices differ %.2f"%(abs(X@(T@T.T@s)-X@(np.linalg.pinv(A)@s)).max(),abs(s@T@T.T@s-s@np.linalg.pinv(A)@s),np.linalg.norm(T@T.T-np.linalg.pinv(A))))
