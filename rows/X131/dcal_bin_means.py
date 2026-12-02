import numpy as np
rng=np.random.default_rng(2)
B=10; n=400000
x=rng.normal(size=n); lam=np.exp(0.5*x); d=rng.exponential(1/lam)
for dep,label in [(True,'censoring depends on x (cond. independent)'),(False,'censoring marginally independent of x')]:
    c=rng.exponential(1/(1.0*np.exp(1.0*x))) if dep else rng.exponential(1.0,size=n)
    t=np.minimum(d,c); delta=d<=c; s=np.maximum(np.exp(-lam*t),1e-5)
    j=np.clip(np.ceil(B*s).astype(int),1,B)
    b=np.zeros(B); np.add.at(b,j[delta]-1,1.0)
    cs=s[~delta]; cj=j[~delta]
    for k in range(1,B+1):
        b[k-1]+=np.sum(1/(B*cs)[cj>k]) + np.sum((1-(cj-1)/(B*cs))[cj==k])
    print(label,'cens frac %.2f'%np.mean(~delta)); print(np.round(b/n,4))
# wrong model: ignores x (marginal exponential)
lam_bar=1/np.mean(d)
for dep in [True]:
    c=rng.exponential(1/(1.0*np.exp(1.0*x))); t=np.minimum(d,c); delta=d<=c
    s=np.maximum(np.exp(-lam_bar*t),1e-5)
    j=np.clip(np.ceil(B*s).astype(int),1,B)
    b=np.zeros(B); np.add.at(b,j[delta]-1,1.0)
    cs=s[~delta]; cj=j[~delta]
    for k in range(1,B+1):
        b[k-1]+=np.sum(1/(B*cs)[cj>k]) + np.sum((1-(cj-1)/(B*cs))[cj==k])
    print('misspecified (drops x), cond-indep censoring'); print(np.round(b/n,4))
