"""X359 prototype: the projection with a declared mechanism g0, without the alternation. Plain numpy, no library code.
 once: (8) at g0; Q_r = regression of phi_j (Y - Q*) on g0 within each arm; tilt g0 along Q_r/g0, covariate held at g0 (a convex logistic fit, solved on the span of its columns);
       (8) at the tilted g*. Curve: D*(Q*, g*) - sum_a s_a Q_r,a/g0_a (1_a - g*_a).
 loop: the same with Q_r refitted and the tilt repeated from g0 until nothing moves (at most 50 rounds).   tmle: (8) at g0 only.  BACK=1 drops a tilt that leaves the bounds.
 shift: g0 is never moved. (8) is solved to the mean of the known-mean-zero term instead of to zero: P_n[h (Y - Q*)] = P_n[sum_a s_a Q_r,a/g0_a (1_a - g0_a)]. Curve: D*(Q*, g0) minus that term.
FOLDS=5 cross-fits the outcome regression and Q_r.
python fixed.py draws first_seed laws outcomes learners sizes"""
import sys;import measure as M,numpy as np,warnings
from multiprocessing import Pool
from scipy.special import expit,logit
from sklearn.linear_model import LinearRegression,LogisticRegression
import os;BACK=os.environ.get("BACK","0")=="1";FELL=[0]
def tilt(y,off,H,cut=1e-9):
    """The logistic fit of y on H with an offset, on the span of the columns. Returns the fitted linear predictor and the largest unit-scaled score."""
    s=np.sqrt((H**2).mean(0));s[s==0]=1;U,d,_=np.linalg.svd(H/s,full_matrices=False);U=U[:,d>cut*max(d[0],1e-300)]*np.sqrt(len(H));e=np.zeros(U.shape[1]);ll=lambda e:(y*(off+U@e)-np.logaddexp(0,off+U@e)).sum();l=ll(e)
    for _ in range(100):
        p=expit(off+U@e);G=U.T@(y-p)
        if abs(G).max()/len(H)<1e-13: break
        st=np.linalg.solve((U*(p*(1-p))[:,None]).T@U,G);c=1.
        while ll(e+c*st)<l-1e-10*max(1,abs(l)) and c>1e-9: c/=2
        e=e+c*st;l=ll(e)
        if abs(c*st).max()<1e-12: break
    return off+U@e,abs(U.T@(y-expit(off+U@e))).max()/len(H)
FOLDS=int(os.environ.get("FOLDS","1"));FO=lambda n:np.arange(n)%FOLDS   # rows are exchangeable
def cf(m,X,y,Xs,rows,prob=False):
    """Fit on the rows, predict every row; with FOLDS>1 each fold from the others."""
    from sklearn.base import clone
    o=np.zeros((len(Xs[0]),len(Xs)));fo=FO(len(X))
    for k in range(FOLDS):
        t=fo==k;u=rows&(~t if FOLDS>1 else True);h=clone(m).fit(X[u],y[u])
        for i,Z in enumerate(Xs): o[t,i]=h.predict_proba(Z[t])[:,1] if prob else h.predict(Z[t])
    return o
def prep(f,law,out):
    cov=["V","W"] if law in M.TWO else ["age","sex","W"]+(["s1","s2"] if law=="strata" else []);X=f[cov].to_numpy(float);A=f.A.to_numpy(float);Y=f.Y.to_numpy(float)
    m=LogisticRegression(C=np.inf,max_iter=2000) if out=="binary" else LinearRegression();D=lambda a:np.column_stack([np.broadcast_to(a,A.shape),(X-X.mean(0))/X.std(0)]);PR=cf(m,D(A),Y,[D(0.),D(1.)],np.ones(len(Y),bool),out=="binary")
    P=lambda a:PR[:,int(a)];lo,hi=(0.,1.) if out=="binary" else (Y.min()-.1*np.ptp(Y),Y.max()+.1*np.ptp(Y))
    q=[logit(np.clip((P(a)-lo)/(hi-lo),1e-6,1-1e-6)) for a in(0.,1.)];B=f[M.MOD(law)].to_numpy(float);c=B.mean(0)*(law not in M.TWO);phi=np.column_stack([np.ones(len(B)),B-c])
    T=np.eye(3);T[0,1:]=-c;return A,(Y-lo)/(hi-lo),hi-lo,phi,q,f.p1.to_numpy(float),T
def fits(A,y,span,phi,q,g0,T,k,which=os.environ.get("WHICH","tmle,once,shift").split(",")):
    I=[1-A,A];n=len(A);G0=[1-g0,g0];Mi=np.linalg.inv(phi.T@phi/n);out={}
    def eight(q,g,goal=0.):
        G=[1-g,g];h=[-phi/G[0][:,None],phi/G[1][:,None]];s=np.sqrt(((A[:,None]*h[1]+(1-A)[:,None]*h[0])**2).mean(0));obs=A[:,None]*h[1]+(1-A)[:,None]*h[0]
        e=np.zeros(phi.shape[1]);off=np.where(A==1,q[1],q[0])
        for _ in range(100):
            p=expit(off+obs/s@e);S=(obs/s).T@(y-p)/n-goal/s
            if abs(S).max()<1e-13: break
            st=np.linalg.solve((obs/s*(p*(1-p))[:,None]).T@(obs/s)/n,S);c=1.;ob=lambda e:(y*(off+obs/s@e)-np.logaddexp(0,off+obs/s@e)).mean()-(goal/s@e if np.ndim(goal) else 0.);o0=ob(e)
            while ob(e+c*st)<o0-1e-12*max(1,abs(o0)) and c>1e-9: c/=2
            e=e+c*st
        return [q[a]+h[a]/s@e for a in(0,1)]
    def curve(q,g,DA):
        Q=[expit(v) for v in q];t=Q[1]-Q[0];b=Mi@(phi.T@t/n);r=y-np.where(A==1,Q[1],Q[0]);D=phi*(t-phi@b+np.where(A==1,1/g,-1/(1-g))*r)[:,None]-DA
        return T@b*span,(D@Mi@T.T)*span
    q8=eight(q,g0)
    if "tmle" in which: out["tmle"]=curve(q8,g0,0)
    for name,R in(("once",1),("loop",50)):
        if name not in which: continue
        qs=q8;g=g0;last=None
        for i in range(R):
            Qr=[]
            for a in(0,1):
                r=y-expit(qs[a]);m=I[a]==1
                Qr.append(np.column_stack([cf(M.reduced(k)["reduced_outcome_learner"],G0[a][:,None],phi[:,j]*r,[G0[a][:,None]],m)[:,0] for j in range(phi.shape[1])]))
            H=np.column_stack([-Qr[0]/G0[0][:,None],Qr[1]/G0[1][:,None]]);g=expit(tilt(A,logit(g0),H)[0]);lo=min(g0.min(),1-g0.max(),5/(np.sqrt(n)*np.log(n)))
            if BACK and (g.min()<lo or g.max()>1-lo): g=g0;Qr=[0*v for v in Qr];FELL[0]=1   # the tilt left the bounds: the ordinary TMLE
            qs=eight(q8,g)
            now=np.concatenate(qs)
            if last is not None and abs(now-last).max()<1e-9: break
            last=now
        DA=Qr[1]/G0[1][:,None]*(A-g)[:,None]-Qr[0]/G0[0][:,None]*((1-A)-(1-g))[:,None]
        out[name]=curve(qs,g,DA)
    if "shift" in which:
        qs=q8;Qr=[]
        for a in(0,1): m=I[a]==1;r=y-expit(qs[a]);Qr.append(np.column_stack([cf(M.reduced(k)["reduced_outcome_learner"],G0[a][:,None],phi[:,j]*r,[G0[a][:,None]],m)[:,0] for j in range(phi.shape[1])]))
        DA=Qr[1]/G0[1][:,None]*(A-g0)[:,None]-Qr[0]/G0[0][:,None]*((1-A)-(1-g0))[:,None];out["shift"]=curve(eight(q8,g0,DA.mean(0)),g0,DA)
    return out
def go(t):
    law,out,k,n,s=t;f,_=M.draw(law,out,n,np.random.default_rng([s,n]));warnings.simplefilter("ignore")
    FELL[0]=0;o=fits(*prep(f,law,out),k)
    return t[:4],{a:(b,D.std(0,ddof=1)/np.sqrt(n),abs(D.mean(0))/D.std(0),FELL[0]) for a,(b,D) in o.items()}
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);L=[x.split(",") for x in sys.argv[3:7]];J=[(l,o,k,int(n),s0+s) for l in L[0] for o in L[1] for k in L[2] for n in L[3] for s in range(m)];R={}
    for l in L[0]:
        for o in L[1]: M.truth(o,l)
    with Pool(4) as p:
        for k,o in p.imap_unordered(go,J,4):
            for a,v in o.items(): R.setdefault(k,{}).setdefault(a,[]).append(v)
    z=lambda v:" ".join(f"{x:.3f}" for x in v)
    for k,d in sorted(R.items()):
        t=M.truth(k[1],k[0]);sd=np.std([v[0] for v in d["tmle"]],0)
        for a,v in d.items(): b=np.array([x[0] for x in v]);se=np.array([x[1] for x in v]);print(*k,f"{a:5s} n={len(v)} cover",z((abs(b-t)<1.96*se).mean(0)),"| bias/sd",z((b-t).mean(0)/b.std(0)),"| spread/tmle",z(b.std(0)/sd),"| SE/spread",z(se.mean(0)/b.std(0)),"| mean curve, max",f"{max(x[2].max() for x in v):.0e}","" if a=="tmle" else f"| fell back {np.mean([x[3] for x in v]):.3f}",flush=True)
