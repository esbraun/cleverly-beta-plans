"""Shift form against three ways to subtract C: how often the shifted equation (8) has no root, and coverage and spread.
 tmle: (8) only.  shift: logistic second step (the plan).  add: beta - M^-1 P_n C, curve at Q1 less C.  lin: linear second step along h, curve at the moved Q less C.
 noroot: draws where (8) itself is solved and the shifted (8) is not (score above 1e-9), confirmed by a linear program for p in [s,1-s], H'p = H'Y - sum C.
 seen: of those, how many the library's separated_rows flags on the response Y - h c.  ratio: smallest |score| / (1e-3 SE/sqrt n) over them, the bar of score_check.
CLIP=1 keeps every fitted Q_r,j,a inside the range of its own regression targets in arm a.
python additive.py draws first_seed laws outcomes learners sizes   (PYTHONPATH = library and the plan's evidence folder)"""
import sys,warnings,numpy as np,pandas as pd
from multiprocessing import Pool
from scipy.special import expit,logit
from scipy.optimize import linprog
import fixed as F,measure as M
from cleverly.fluctuation._score import separated_rows
from sklearn.linear_model import LogisticRegression,LinearRegression
import os;CLIP=os.environ.get("CLIP","0")=="1"
def sites(law,out,n,r):
    """randomized trials with a binary modifier: rsite = the review's law; msite = four sites 40/30/20/10% at 1/3,.45,.5,.6, outcome 30%, modifier 30%; rare = msite with outcome 8%, modifier 15%"""
    g=r.choice([.49,.50,.51,.80],n,p=[.32,.33,.34,.01]) if law=="rsite" else r.choice([1/3,.45,.5,.6],n,p=[.4,.3,.2,.1])
    pv,py={"rsite":(.05,.5),"msite":(.3,.3),"rare":(.15,.08)}[law]
    w=r.normal(size=n);v=(r.random(n)<pv)*1.;A=(r.random(n)<g)*1.;Y=(r.random(n)<py)*1.
    m=LogisticRegression(C=np.inf,max_iter=500).fit(np.c_[w,v,A],Y)
    q=[logit(np.clip(m.predict_proba(np.c_[w,v,np.full(n,a)])[:,1],1e-6,1-1e-6)) for a in(0.,1.)]
    return A,Y,1.,np.c_[np.ones(n),v],q,g,np.eye(2)
def solve(y,off,X,goal):
    s=np.sqrt((X**2).mean(0));Z=X/s;e=np.zeros(X.shape[1]);ob=lambda e:(y*(off+Z@e)-np.logaddexp(0,off+Z@e)).mean()-goal/s@e;l=ob(e)
    for _ in range(200):
        p=expit(off+Z@e);S=Z.T@(y-p)/len(y)-goal/s
        if abs(S).max()<1e-12: break
        try: st=np.linalg.solve((Z*(p*(1-p))[:,None]).T@Z/len(y)+1e-14*np.eye(len(e)),S)
        except np.linalg.LinAlgError: break
        c=min(1.,20/abs(Z@st).max())
        while ob(e+c*st)<l-1e-12*max(1,abs(l)) and c>1e-9: c/=2
        e=e+c*st;l=ob(e)
        if not np.isfinite(l) or abs(e).max()>1e4: break
    p=expit(off+Z@e);return e/s,X.T@(y-p)/len(y)-goal
def feasible(X,t):
    s=np.sqrt((X**2).mean(0));n,k=X.shape;A=np.c_[(X/s).T,np.zeros(k)];I=np.eye(n)
    r=linprog(np.r_[np.zeros(n),-1.],A_eq=A/n,b_eq=t/s/n,A_ub=np.r_[np.c_[-I,np.ones(n)],np.c_[I,np.ones(n)]],b_ub=np.r_[np.zeros(n),np.ones(n)],bounds=[(None,None)]*n+[(None,None)],method="highs")
    return r.status==0 and -r.fun>1e-9
def go(t):
    law,out,k,n,s=t;warnings.simplefilter("ignore");r=np.random.default_rng([s,n])
    if law in("rsite","msite","rare"): A,y,span,phi,q,g,T=sites(law,out,n,r)
    else: f,_=M.draw(law,out,n,r);A,y,span,phi,q,g,T=F.prep(f,law,out)
    G=[1-g,g];h=[-phi/G[0][:,None],phi/G[1][:,None]];pick=lambda u:np.where((A==1)[:,None] if u[0].ndim==2 else A==1,u[1],u[0]);H=pick(h);Mi=np.linalg.inv(phi.T@phi/n)
    e,S=solve(y,pick(q),H,np.zeros(phi.shape[1]))
    if abs(S/np.sqrt((H**2).mean(0))).max()>1e-9 or abs(e@H.T).max()>30: return t[:4],None
    q1=[q[a]+h[a]@e for a in(0,1)];Q=[expit(v) for v in q1]
    try: Qr=[np.column_stack([M.reduced(k)["reduced_outcome_learner"].fit(G[a][A==a,None],(phi[:,j]*(y-Q[a]))[A==a]).predict(G[a][:,None]) for j in range(phi.shape[1])]) for a in(0,1)]
    except Exception: return t[:4],None
    if CLIP: Qr=[np.clip(Qr[a],(phi*(y-Q[a])[:,None])[A==a].min(0),(phi*(y-Q[a])[:,None])[A==a].max(0)) for a in(0,1)]
    C=Qr[1]/g[:,None]*(A-g)[:,None]+Qr[0]/G[0][:,None]*(A-g)[:,None];c=C.mean(0)
    def cur(Q,C,shift=0.):
        t=Q[1]-Q[0];b=Mi@(phi.T@t/n);D=phi*(t-phi@b)[:,None]+H*(y-pick(Q))[:,None]-C;D=D@Mi.T
        return T@(b-shift)*span,(D@T.T).std(0,ddof=1)/np.sqrt(n)*span
    o={"tmle":cur(Q,0.),"add":cur(Q,C,Mi@c)}
    d=np.linalg.lstsq(H.T@H/n,-c*-1,rcond=None)[0];o["lin"]=cur([Q[a]-h[a]@d for a in(0,1)],-0.+C)
    # sign: P_n h(Y-Q*) = P_n C needs Q* = Q1 - h d with P_n hh' d = P_n C
    e,S=solve(y,pick(q1),H,c);bad=abs(S/np.sqrt((H**2).mean(0))).max()>1e-9
    o["shift"]=cur([expit(q1[a]+h[a]@e) for a in(0,1)],C);info=None
    if bad: info=(feasible(H,H.T@y-n*c),int(separated_rows(H,y-H@d,np.ones(n)).sum()),float((abs(Mi@S)/(1e-3*o["shift"][1]/span)).max()) if law not in M.TWO+("trial","strata","score") else float((abs(T@Mi@S)*span/(1e-3*o["shift"][1])).max()))
    return t[:4],(o,info)
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);L=[x.split(",") for x in sys.argv[3:7]];z=lambda v:" ".join(f"{x:.3f}" for x in v)
    with Pool(2) as p:
        for l in L[0]:
            for out in L[1]:
                tr=np.zeros(2) if l in("rsite","msite","rare") else M.truth(out,l)
                for k in L[2]:
                    for n in map(int,L[3]):
                        R=[b for _,b in p.imap_unordered(go,[(l,out,k,n,s0+s) for s in range(m)],8)];X=[r for r in R if r];I=[r[1] for r in X if r[1]]
                        print(f"\n{l} {out} {k} {n}: (8) unsolved or skipped {m-len(X)}, shifted noroot {len(I)}/{len(X)}",f"LP says feasible {sum(i[0] for i in I)}, seen {sum(i[1]>0 for i in I)}, ratio min {min(i[2] for i in I):.0f}" if I else "",flush=True)
                        for tag,XX in (("all",X),("rooted",[r for r in X if not r[1]]),("noroot",[r for r in X if r[1]])):
                            if len(XX)<20 or (tag!="all" and not I) or (tag=="noroot" and l not in("rsite","msite","rare")): continue
                            sd=None
                            for a in("tmle","shift","add","lin"):
                                b=np.array([r[0][a][0] for r in XX]);se=np.array([r[0][a][1] for r in XX]);sd=b.std(0) if a=="tmle" else sd
                                print(f"  {tag:6s} {a:5s} cover",z((abs(b-tr)<1.96*se).mean(0)),"| bias/sd",z((b-tr).mean(0)/b.std(0)),"| spread/tmle",z(b.std(0)/sd),"| SE/spread",z(se.mean(0)/b.std(0)),"| median SE/tmle",z(np.median(se/np.array([r[0]["tmle"][1] for r in XX]),0)),flush=True)
