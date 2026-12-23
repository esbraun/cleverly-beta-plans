import numpy as np
def fit(X,y,w): 
    M=X*w[:,None]; return np.linalg.solve(M.T@X,M.T@y)
for n,p in((500,50),(500,125)):
    rng=np.random.default_rng([5,p]); e=[];hc=[];bs=[];cov=[]
    for i in range(400):
        x=rng.normal(size=(n,p)); a=rng.binomial(1,.5,n); y=x[:,0]+rng.normal(size=n); X=np.column_stack([np.ones(n),a,x])
        b=fit(X,y,np.ones(n)); r=y-X@b; e.append(b[1]); hc.append(4*np.mean(r**2)/n)
        z=[fit(X,y,rng.multinomial(n,np.ones(n)/n).astype(float))[1] for _ in range(100)]
        bs.append(np.var(z,ddof=1)); 
    s=np.std(e); print(n,p,"IC SE/SD",round(np.sqrt(np.mean(hc))/s,3),"pairs-bootstrap SE/SD",round(np.sqrt(np.mean(bs))/s,3))
