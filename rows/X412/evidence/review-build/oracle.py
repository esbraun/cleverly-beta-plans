"""Independent loop version of the rule vs the module, over random laws."""
import numpy as np, pandas as pd, warnings, sys
warnings.filterwarnings("ignore")
from scipy.stats import beta
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from cleverly.estimators import TMLE
from cleverly.validation import interval_check as ic
def cp(k,n):
    if n==0: return 0.,1.
    return (0. if k==0 else beta.ppf(.025,k,n-k+1)),(1. if k==n else beta.ppf(.975,k+1,n-k))
def cellavg(keys,v):
    d={}
    for i,k in enumerate(map(tuple,keys)): d.setdefault(k,[]).append(i)
    o=np.empty_like(v)
    for ix in d.values(): o[ix]=v[ix].mean(0)
    return o
def best(p,m,w,A,Y):
    p=np.round(p,12); s=[];
    for c in np.unique(p):
        S=p<=c; f=S&A; L,U=cp(int(Y[f].sum()),int(f.sum()))
        now=(p[S]@m[S]/p[S].sum()) if p[S].sum()>0 else m[S].mean()
        up=(U-now)/(1-now) if U>now else 0; dn=(now-L)/now if L<now else 0
        ch=max(abs((w[S]*up*(1-m[S])).sum()),abs((w[S]*dn*m[S]).sum()))/w.sum()
        r=min((p[S]*m[S]).sum(),(p[S]*(1-m[S])).sum())
        s.append((ch/np.sqrt(1+r),S,up,dn,L,U))
    i=int(np.argmax([x[0] for x in s])); top=sorted([x[0] for x in s])[-2:]
    return s[i],top
bad=0;N=0;ties=0
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    r=np.random.default_rng(seed); n=int(r.integers(80,500)); K=int(r.integers(2,4))
    X=np.c_[r.integers(0,4,n),r.integers(0,3,n)] if seed%2 else r.normal(size=(n,2))
    lp=np.c_[np.zeros(n),*(r.normal(0,1.2,(K-1,2))@X.T/ (1 if seed%2==0 else 2)+r.normal(0,.7,(K-1,1)))]
    P=np.exp(lp);P/=P.sum(1,keepdims=True)
    A=(r.random((n,1))>P.cumsum(1)[:,:-1]).sum(1)
    if min(np.bincount(A,minlength=K))<8: continue
    Y=r.binomial(1,1/(1+np.exp(-(X@r.normal(0,.7,2)+r.normal(0,1)+A*r.normal()))))
    df=pd.DataFrame(dict(X1=X[:,0],X2=X[:,1],A=A,Y=Y)); kw={}
    decl=seed%3==0
    est=("ey","ate","att","atc","rr","or") if not (decl and 0) else ()
    opt=dict(cross_fit=bool(seed%4>1),n_folds=5,outcome_learner=LogisticRegression() if seed%5 else DecisionTreeClassifier(min_samples_leaf=15),random_state=seed)
    if decl:
        names=[f"p{k}" for k in range(K)]
        kw["treatment_probabilities"]=P[:,1] if K==2 else {k:P[:,k] for k in range(K)}
    else: opt["treatment_learner"]=LogisticRegression()
    try: fit=TMLE(estimands=est,**opt).fit(df,outcome="Y",treatment="A",covariates=["X1","X2"],**kw).single()
    except Exception as e: print(seed,type(e).__name__,str(e)[:100]); continue
    g=P if decl else fit.nuisance.propensity.values
    m=np.column_stack([fit.nuisance.outcome.arms[float(k)] for k in range(K)])
    keys=np.c_[X,P] if decl else X
    G=g if decl else cellavg(keys,g); M=cellavg(keys,m)
    for name in fit.estimates:
        ref=ic.interval_check_refusal(fit,name)
        if ref: print(seed,name,ref.condition[:70]); continue
        stem=name.split("[")[0]
        import re
        q=[int(x) for x in re.findall(r"\d+",name[len(stem):] if "[" in name else "")]
        if stem in("ey",): arms=q[:1]
        elif stem in("ey0","ey1"): arms=[int(stem[2])]
        else: arms=q[:2] if len(q)>=2 else [1,0]
        w={"att":G[:,arms[0]],"atc":G[:,arms[-1]]}.get(stem,np.ones(n))
        tgt=ic._target(fit,name); mg,mm=ic._predictions(fit)
        gr,wo,om=ic._populations(fit.data,tgt,mg,mm)
        exp=[]
        for nm,st in zip(ic._SCENARIOS,(-1,-.5,0,.5,1)):
            mv=M.copy()
            for j,a in enumerate(arms):
                (sc,S,up,dn,L,U),top=best(G[:,a],M[:,a],w,A==a,Y)
                if set(np.flatnonzero(S))!=set(gr[j].positions):
                    if top[1]-top[0]<1e-12*top[1]: ties+=1
                    else: bad+=1; print("GROUP",seed,name,a,S.sum(),gr[j].people,top)
                d=st if j==0 else -st
                mv[S,a]=M[S,a]+abs(d)*(up*(1-M[S,a]) if d>0 else -dn*M[S,a])
            if st and np.abs(mv-M).max()<1e-13: continue
            e=[(w*mv[:,a]).sum()/w.sum() for a in arms]
            t=e[0] if len(e)==1 else e[0]/e[1] if stem=="rr" else e[0]/(1-e[0])/(e[1]/(1-e[1])) if stem=="or" else e[0]-e[1]
            exp.append((nm,t))
        N+=1
        got=[(x.name,x.truth) for x in wo]
        if [x[0] for x in got]!=[x[0] for x in exp] or not np.allclose([x[1] for x in got],[x[1] for x in exp],rtol=1e-9,atol=1e-11) or np.any(np.diff([x[1] for x in got])<-1e-12): bad+=1; print("ROWS",seed,name,got,exp)
print("checked",N,"bad",bad,"ties",ties)
