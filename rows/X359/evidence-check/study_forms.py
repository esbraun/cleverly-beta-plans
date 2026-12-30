"""The registered law P, declared probabilities, outcome regression without W2: shift, additive and linear forms with cubic Q_r or a 100-bin step function. python study_forms.py draws learner n  (CLIP=1 bounds Q_r)"""
import sys,numpy as np
from multiprocessing import Pool
import additive as D,fixed as F,measure as M
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer
from scipy.special import logit
from tests.studies import projection_methods_law as P
old=M.reduced
M.reduced=lambda k:dict(reduced_outcome_learner=make_pipeline(SplineTransformer(n_knots=int(k[4:])+1,knots="quantile",extrapolation="continue",degree=0),LinearRegression(fit_intercept=False))) if k.startswith("bins") else old(k)
def site(law,out,n,r):
    f=P.sample(n,r);A,Y,w=(f[c].to_numpy(float) for c in("A","Y","W1"));X=lambda a:np.c_[np.broadcast_to(a,A.shape),w];m=LogisticRegression(C=np.inf,max_iter=500).fit(X(A),Y)
    return A,Y,1.,np.c_[np.ones(n),w],[logit(m.predict_proba(X(a))[:,1]) for a in(0.,1.)],f.p1.to_numpy(float),np.eye(2)
D.sites=site
if __name__=="__main__":
    m,k,n=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]);big=P.sample(4_000_000,np.random.default_rng(5));w1,w2=big.W1.to_numpy(),big.W2.to_numpy();b=np.linalg.lstsq(np.c_[np.ones(len(w1)),w1],P.qbar0(1.,w1,w2)-P.qbar0(0.,w1,w2),rcond=None)[0]
    with Pool(2) as p: X=[x for _,x in p.imap_unordered(D.go,[("rsite","b",k,n,10**5+s) for s in range(m)],8) if x]
    print(f"law P {k} {n}: draws {len(X)}, shifted noroot {sum(x[1] is not None for x in X)}")
    for a in("tmle","shift","add","lin"):
        q=np.array([x[0][a][0] for x in X]);s=np.array([x[0][a][1] for x in X]);sd=q.std(0) if a=="tmle" else sd;print("  ",a,"cover",(abs(q-b)<1.96*s).mean(0).round(3),"bias/sd",((q-b).mean(0)/q.std(0)).round(3),"spread/tmle",(q.std(0)/sd).round(3),"SE/spread",(s.mean(0)/q.std(0)).round(3),flush=True)
