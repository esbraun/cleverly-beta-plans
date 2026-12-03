import numpy as np
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(3); N=400000
W=rng.normal(size=(N,2)); pi=1/(1+np.exp(-(-1+0.8*W[:,0]+0.8*W[:,1]+0.8*W[:,0]*W[:,1]))); A=(rng.random(N)<pi)*1.
pb=LogisticRegression(C=np.inf,max_iter=2000).fit(W,A).predict_proba(W)[:,1]
for name,h in [("W1",W[:,0]),("W2",W[:,1]),("W1W2",W[:,0]*W[:,1])]:
    s=np.sqrt(0.5*(h[A==1].var()+h[A==0].var()))
    w1=A/pb; w0=(1-A)/(1-pb)
    smd=(np.sum(w1*h)/w1.sum()-np.sum(w0*h)/w0.sum())/s
    # IF-based sd per sqrt(n)
    m1=np.sum(w1*h)/w1.sum(); m0=np.sum(w0*h)/w0.sum()
    phi=(w1*(h-m1)/w1.mean()-w0*(h-m0)/w0.mean())/s
    print(name,"SMD_w",round(smd,4),"sd*sqrt(n)",round(phi.std(),3),"z at n=2000",round(smd/(phi.std()/np.sqrt(2000)),2))
