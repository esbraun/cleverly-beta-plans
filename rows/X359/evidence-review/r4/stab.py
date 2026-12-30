"""A change of 1e-12 in the declared logit: move of the corrected point in SE, own form with the study's reduced learners. python stab.py  (needs PYTHONPATH as the plan's scripts)"""
import numpy as np,warnings,sys;warnings.simplefilter("ignore")
import addform as X,additive as D,fixed as F,measure as M
from scipy.special import expit,logit
for k in("cubic","linear"):
    for law in("trial","strata","score","two","msite"):
        mv=[]
        for s in range(40):
            r=np.random.default_rng([s,1000])
            if law=="msite": A,y,span,phi,q,g,T=D.sites(law,"b",1000,r)
            else: f,_=M.draw(law,"continuous",1000,r);A,y,span,phi,q,g,T=F.prep(f,law,"continuous")
            n=len(A);o=[]
            for e in(0,1e-12):
                gg=expit(logit(g)+e*r.normal(size=n)) if e else expit(logit(g));G=[1-gg,gg];h=[-phi/G[0][:,None],phi/G[1][:,None]];H=np.where((A==1)[:,None],h[1],h[0])
                ep,_=D.solve(y,np.where(A==1,q[1],q[0]),H,np.zeros(phi.shape[1]));Q=[expit(q[a]+h[a]@ep) for a in(0,1)];Mi=np.linalg.inv(phi.T@phi/n);C=X.Cof(A,y,Q,phi,G,k,"x");t=Q[1]-Q[0]
                b=Mi@(phi.T@t/n)-Mi@C.mean(0);E=(phi*(t-phi@b)[:,None]+H*(y-np.where(A==1,Q[1],Q[0]))[:,None]-C)@Mi.T;o.append((T@b,(E@T.T).std(0)/np.sqrt(n)))
            mv.append((abs(o[1][0]-o[0][0])/o[0][1]).max())
        print(k,law,f"largest move {max(mv):.0e} SE, median {np.median(mv):.0e}",flush=True)
