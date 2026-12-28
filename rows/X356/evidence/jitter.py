"""X356: is the alternation stable? The primary treatment predictions are perturbed on the logit by eps * N(0,1), 3 draws; the move of the estimate in its SE.
Target: ate (arm means, no projection), slope (canonical basis), rawslope (user's basis, one coding). python jitter.py [seeds] [guard, eg Qg]"""
import sys,warnings,numpy as np
from multiprocessing import Pool
from scipy.special import expit,logit
import os
import canon as C,size as S,ranked
if os.environ.get('RANK'): ranked.CUT[0],ranked.SKIP[0]=map(float,os.environ['RANK'].split(','));ranked.install()
class Jit(S.FixedC):
    def __init__(self,model=None,drop=None,eps=0.,draw=0): self.model=model;self.drop=drop;self.eps=eps;self.draw=draw
    def predict_proba(self,X):
        p=super().predict_proba(X)[:,1];p=expit(logit(p)+self.eps*np.random.default_rng(self.draw).normal(size=len(p)));return np.column_stack([1-p,p])
def go(t):
    target,kind,law,seed,guard,eps,draw=t;f=S.frame(seed,600,law,"normal");f.pop("G");f["U"]=f["V"];f["V"]=2*f["V"]
    C.CFG.update(BASIS="raw" if target=="rawslope" else "canon",DIGITS=10,JITTER=0.)
    kw=dict(estimands=("ate",)) if target=="ate" else dict(effect_modification=S.EffectModification(S.Linear(["V"]),S.Modifiers(["V"]),"difference"))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try: r=S.DRTMLE(outcome_learner=S.PRIMARY["outcome_learner"],treatment_learner=Jit(S.LogisticRegression(C=np.inf),0,eps,draw),cross_fit=False,simultaneous=False,q_bounds=(-15.,35.),random_state=0,guard=guard,**S.learners(kind),**kw).fit(f,outcome="Y",treatment="A",covariates=["V","U","W"]).single()
        except Exception as z: return t,type(z).__name__+str(z)[:150]
    es=list(r.estimates.values());x=next(iter(r.fluctuations.values())).reduction
    if target=="ate": e=[v for k,v in r.estimates.items() if "ate" in str(k).lower()][0];return t,(e.psi,e.plugin_std_error,x.exit_reason)
    T=C.LAST["T"];b=T@np.array([e.psi for e in es]);ic=np.column_stack([e.influence_curve for e in es])@T.T
    return t,(b[-1],ic[:,-1].std(ddof=1)/np.sqrt(len(ic)),x.exit_reason)
if __name__=="__main__":
    n=int(sys.argv[1]);g=tuple(sys.argv[2]) if len(sys.argv)>2 else ("Q","g");R={}
    J=[(t,k,l,s,g,e,d) for t in(sys.argv[3].split(",") if len(sys.argv)>3 else ("ate","slope","rawslope")) for k in os.environ.get("KINDS","linear,tree").split(",") for l in("both","q_wrong") for s in range(n) for e,d in((0.,0),(1e-12,1),(1e-9,1),(1e-6,1),(1e-4,1),(1e-4,2))]
    with Pool(4) as p:
        for t,o in p.imap(go,J,4): R.setdefault(t[:3],{}).setdefault(t[3],{})[t[5:]]=o
    for k,d in R.items():
        bad=[o for v in d.values() for o in v.values() if isinstance(o,str)]
        if bad: print(*k,bad[0]);continue
        line=[]
        for e,dr in((1e-12,1),(1e-9,1),(1e-6,1),(1e-4,1)):
            m=[abs(v[e,dr][0]-v[0.,0][0])/v[0.,0][1] for v in d.values()];line.append(f"{e:g}: {np.median(m):.0e}, {max(m):.0e}")
        print(*k,"moves, SE (median, max) at eps",*line,[v[0.,0][2] for v in d.values()],flush=True)
