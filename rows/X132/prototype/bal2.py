import numpy as np
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(3); N=400000
for (a,b,c) in [(0,0.3,0.6),(0,0.4,0.8),(-1,0.8,0.0)]:
    W=rng.normal(size=(N,2)); pi=1/(1+np.exp(-(a+b*W[:,0]+b*W[:,1]+c*W[:,0]*W[:,1]))); A=(rng.random(N)<pi)*1.
    pb=LogisticRegression(C=np.inf,max_iter=2000).fit(W,A).predict_proba(W)[:,1] if c else pi
    out=[]
    for name,h in [("W1",W[:,0]),("W1W2",W[:,0]*W[:,1])]:
        s=np.sqrt(0.5*(h[A==1].var()+h[A==0].var()))
        w1=A/pb; w0=(1-A)/(1-pb); m1=np.sum(w1*h)/w1.sum(); m0=np.sum(w0*h)/w0.sum()
        phi=(w1*(h-m1)/w1.mean()-w0*(h-m0)/w0.mean())/s
        out.append((name,round((m1-m0)/s,3),round(phi.std(),2),round((m1-m0)/s/(phi.std()/np.sqrt(2000)),2)))
    print((a,b,c),"pb range",np.round(np.quantile(pb,[0.001,0.999]),3),out)
