"""Hazard walk under scaled_var. python hazard_rule.py m1: the plan's covariance against the one of the reported curves.
python hazard_rule.py fix: the rule on the reported curves, by coding.
python hazard_rule.py b3: the planned joint rule at several codings, with the shipped ridge and with one scaled to each column."""
import sys,numpy as np,routes as r
from multiprocessing import Pool
import cleverly.longitudinal.hazard as h
D=r.ldesign;L=r.ldata;FULL=h._full_metric
def jr(s,x,n): return float(np.sqrt(n*(s@np.linalg.solve(np.cov(x),s)))*min(np.log(n),10))
def rule(state,inputs,hor,score,stop,stopping,combination=None):
    c=combination;n=inputs.n;s=score.ravel()
    x=c.combine(h.influence(state,inputs,hor)[1]).reshape(-1,n);a=jr(s,x,n)
    plug,P=c.project(state,inputs,hor,0);M=c.model;t=h._score_terms(state,inputs,hor)[0]
    y=np.einsum("ikp,ik->ip",M.weighted_design,t[c.regimen,0,c.horizon].T+plug-M.fitted(P.beta)).T
    LOG.append((a,jr(s,y,n),*(x.std(1)/y.std(1)))); use=LOG[-1][1] if MODE=="curve" else a
    return x.std(1,ddof=1)/np.sqrt(n)/np.log(n),use
def scaled(curves,sigma):
    f=curves.reshape(-1,curves.shape[-1]);d=np.sqrt(sigma.reshape(-1));R=(f/d[:,None])@(f/d[:,None]).T/f.shape[1]
    R[np.diag_indices(len(d))]=1.;return (R+h.SIGMA_FLOOR*np.eye(len(d)))*np.outer(d,d)
def go(t):
    global LOG,MODE
    fixr,mode,which,b,seed,eff=t;LOG=[];MODE=mode;h._rule_state=rule;h._full_metric=scaled if fixr else FULL
    def data(s,n,lo,hi,surv):
        q=np.random.default_rng(seed);w=q.normal(size=n);a=q.binomial(1,.5,n);p=lambda k:1/(1+np.exp(-(-1.6+.3*k+a*(-.4+eff*w)+.5*eff*w)))
        y1=q.binomial(1,p(0));y2=np.where(y1==1,1,q.binomial(1,p(1)));return r.pd.DataFrame(dict(W=lo+(hi-lo)*w,A=a,Y1=y1,Y2=y2,C1=1,C2=1))
    r.ldata=data;m=b if which=="all" else 1
    r.ldesign=lambda *a:m*D(*a)
    o=r.job(("ltmle",dict(survival_model="hazard",targeting="one_step",stopping="scaled_var"),(0,1) if which=="all" else (0,b)))
    r.ldesign=D
    return t,(o[1]*m,o[2]*m,len(LOG),[round(v,4) for v in LOG[-1]]) if len(o)>2 else o[1][:120]
if __name__=="__main__":
    if sys.argv[1]=="m1": J=[(0,"cell","all",1,s,e) for e in(.6,1.5,3.) for s in range(4)]
    elif sys.argv[1]=="fix": J=[(1,"curve","all",1,s,e) for e in(.6,1.5,3.) for s in(0,1)]+[(1,"curve","W",b,0,1.5) for b in(10,1e3,1e-4)]
    else: J=[(f,"cell",w,b,0,.6) for f in(0,1) for w,bs in(("all",(1,1e-3,1e-5,1e-6)),("W",(1,10,1e3,1e-3,1e-4))) for b in bs]
    with Pool(4) as p:
        for t,o in p.imap(go,J): print(*t,o,flush=True)
