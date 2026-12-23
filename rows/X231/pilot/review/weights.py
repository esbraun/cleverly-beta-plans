import numpy as np;from theory import ev
rng=np.random.default_rng(8);res=[]
for rep in range(300):
    K=9;n=2000;a=np.r_[np.zeros(K),np.ones(n-K)];w=rng.lognormal(0,.8,n);w/=w.mean();z=a-np.average(a,weights=w)
    kish=w[:K].sum()**2/(w[:K]**2).sum()
    A=np.zeros((n,1,1));D=A.copy();D[:,0,0]=z;A[:,0,0]=w*z
    S,B,C,c,e,_=ev(A,D,np.eye(1),n);res.append((kish,B[0,0]/S[0,0],C[0,0]/S[0,0]))
r=np.array(res);r=r[(r[:,0]>=5)];print('weighted thin cell, 9 rows, Kish>=5: n',len(r),'Kish mean',r[:,0].mean().round(2),'plain/true mean,min',r[:,1].mean().round(3),r[:,1].min().round(3),'corrected/true mean,min',r[:,2].mean().round(3),r[:,2].min().round(3))
