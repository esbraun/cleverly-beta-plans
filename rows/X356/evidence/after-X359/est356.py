"""X356 after X359, estimated mechanism: the one-pass form of X359's plan (est.py) with its reduced regressions Q_r and g_r2 fitted on the user's columns or on the orthonormal ones, and mapped back.
Prints the point only, since the interval is withheld. python est356.py draws first_seed law outcome learners size codings rules"""
import sys,time,warnings,numpy as np
from multiprocessing import Pool
import after359 as X,fixed as F,measure as M,est as E
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
def lr(k):
    if k=="hgb": h=X.reduced(k)["reduced_outcome_learner"];return h,HistGradientBoostingClassifier(max_iter=200,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=20,early_stopping=False,random_state=0)
    d=X.reduced(k);return d["reduced_outcome_learner"],d["reduced_treatment_learner"]
from sklearn.base import clone
def one(A,y,span,phi,q,g,k,U):
    """U: the reductions are fitted on phi@U, one column at a time, and mapped back by U^-1."""
    n=len(A);I=[1-A,A];lo=5/(np.sqrt(n)*np.log(n));g=np.clip(g,lo,1-lo);G=[1-g,g];obs=lambda h:np.where((A==1)[:,None],h[1],h[0]);oq=lambda q:np.where(A==1,q[1],q[0]);Z0=phi@U;Ui=np.linalg.inv(U);m,c=lr(k)
    h8=lambda G:[-phi/G[0][:,None],phi/G[1][:,None]];h=h8(G);mv=E.span_fit(y,oq(q),obs(h),h);qs=[q[a]+mv[a] for a in(0,1)]
    Qr=[np.column_stack([clone(m).fit(G[a][I[a]==1,None],(Z0[:,j]*(y-expit(qs[a])))[I[a]==1]).predict(G[a][:,None]) for j in range(3)])@Ui for a in(0,1)]
    gs=np.clip(expit(F.tilt(A,logit(g),np.column_stack([-Qr[0]/G[0][:,None],Qr[1]/G[1][:,None]]))[0]),lo,1-lo);Gs=[1-gs,gs];h=h8(Gs);h10=[]
    for a in(0,1):
        x=expit(qs[a])[:,None];g1=np.clip(clone(c).fit(x,I[a]).predict_proba(x)[:,1],lo,1-lo)
        h10.append(np.column_stack([clone(m).fit(x,Z0[:,j]*(I[a]-Gs[a])/Gs[a]).predict(x) for j in range(3)])@Ui/g1[:,None])
    Z=np.zeros_like(phi);both=[np.column_stack([h[0],h10[0],Z]),np.column_stack([h[1],Z,h10[1]])];mv=E.span_fit(y,oq(qs),obs(both),both);t=expit(qs[1]+mv[1])-expit(qs[0]+mv[0])
    return np.linalg.solve(phi.T@phi/n,phi.T@t/n)*span
def go(t):
    law,out,k,n,s,cs,rs=t;warnings.simplefilter("ignore");f,_=M.draw(law,out,n,np.random.default_rng([s,n]));A,y,span,phi,q,_,T=F.prep(f,law,out);cov=["V","W"] if law in M.TWO else ["age","sex","W"];W=f[cov].to_numpy(float);W=(W-W.mean(0))/W.std(0)
    g=LogisticRegression(C=np.inf,tol=1e-10,max_iter=2000).fit(W,A).predict_proba(W)[:,1];J=np.diag([1,10. if law in M.TWO else 1.,1])
    if law not in M.TWO: J[0,1]=f.age.mean()-50;J[0,2]=f.sex.mean()
    K=np.linalg.inv(J);o={}
    for c in cs:
        for w in rs: B=J@X.CODE[c];o[w,c]=K@one(A,y,span,phi,q,g,k,B@X.RULE[w](phi@B))
    return o
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);law,out=sys.argv[3:5];n=int(sys.argv[6]);cs,rs=sys.argv[7].split(","),sys.argv[8].split(",");tr=M.truth(out,law).copy();z=lambda v,f=".3f":" ".join(f"{x:{f}}" for x in v)
    if law not in M.TWO: tr[0]+=50*tr[1]
    else: tr[1]/=10
    for k in sys.argv[5].split(","):
        t0=time.time()
        with Pool(4) as p: R=list(p.imap_unordered(go,[(law,out,k,n,s0+s,cs,rs) for s in range(m)]))
        ref=("user",cs[0]);sd=np.array([o[ref] for o in R]).std(0);print(f"\nestimated {law} {out} {k} n={n} draws {len(R)} ({time.time()-t0:.0f}s)")
        for a in R[0]: b=np.array([o[a] for o in R]);d=np.array([abs(o[a]-o[ref]) for o in R])/sd;print(f"  {a[0]:5s}{a[1]:8s} bias/sd",z((b-tr).mean(0)/sd),"| spread",z(b.std(0)/sd),"| rmse",z(np.sqrt(((b-tr)**2).mean(0))/sd),"| move in SD: med",z(np.median(d,0),".2g"),"max",z(d.max(0),".2g"),flush=True)
