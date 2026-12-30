"""X356 rev 5: the estimated form solved wholly in the coded columns with the orthonormal rule for its reductions. Largest move of a coefficient between codings, in SDs of the estimate over draws, and how often X359's span cut keeps another number of directions.
python estinv.py draws learners"""
import sys,warnings,numpy as np
from multiprocessing import Pool
import est356 as T,after359 as X,fixed as F,measure as M,est as E
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
N=[]
_sf,_ti=E.span_fit,F.tilt
def rank(H):
    s=np.sqrt((H**2).mean(0));s[s==0]=1;d=np.linalg.svd(H/s,compute_uv=False);N.append(int((d>1e-9*d[0]).sum()))
E.span_fit=lambda y,o,H,Hs,**k:(rank(H),_sf(y,o,H,Hs,**k))[1]
def ti(y,o,H,**k): rank(H);return _ti(y,o,H,**k)
def go(t):
    law,k,s=t;warnings.simplefilter("ignore");f,_=M.draw(law,"continuous",1000,np.random.default_rng([s,1000]));A,y,span,phi,q,_,_=F.prep(f,law,"continuous");cov=["V","W"] if law=="two" else ["age","sex","W"];W=f[cov].to_numpy(float);W=(W-W.mean(0))/W.std(0)
    g=LogisticRegression(C=np.inf,tol=1e-10,max_iter=2000).fit(W,A).predict_proba(W)[:,1];J=np.diag([1,10. if law=="two" else 1.,1]);o=[]
    if law!="two": J[0,1]=f.age.mean()-50;J[0,2]=f.sex.mean()
    F.tilt=ti
    for c in("centred","sodium","tempF"):
        N.clear();p=phi@J@X.CODE[c];o.append((X.CODE[c]@T.one(A,y,span,p,q,g,k,X.gs(p)),tuple(N)))
    return o
if __name__=="__main__":
    m=int(sys.argv[1])
    for k in sys.argv[2].split(","):
        for law in("two","score"):
            with Pool(4) as p: R=p.map(go,[(law,k,s) for s in range(m)])
            B=np.array([[b for b,_ in o] for o in R]);sd=B[:,0].std(0);d=abs(B[:,1:]-B[:,:1])/sd;print(law,k,"draws",m,"move sodium, tempF: median",np.median(d.max(2),0),"max",d.max((0,2)),"above 1e-6",(d.max(2)>1e-6).sum(0),"| other rank",[sum(o[j][1]!=o[0][1] for o in R) for j in(1,2)],flush=True)
