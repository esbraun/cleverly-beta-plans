import sys,warnings
sys.path[:0]=[__import__("os").path.dirname(__import__("os").path.abspath(__file__))]
from crossfit import *
from scipy.special import expit,logit; from scipy.optimize import brentq
warnings.simplefilter("ignore"); r=np.random.default_rng(5)
glm=lambda:S.LogisticRegression(C=np.inf,max_iter=5000,tol=1e-12,solver="newton-cholesky")
for arms in ([0.,1.],[0.,1.,2.]):
  for case in ("plain","weights0","cluster","strong"):
    n=900; V,W=r.normal(size=(2,n)); s=2 if case=="strong" else .6
    L=np.column_stack([np.zeros(n)]+[s*V*(-1)**k-.4*W for k in range(1,len(arms))]); P=np.exp(L);P/=P.sum(1,keepdims=True); P=np.maximum(P,.03); P/=P.sum(1,keepdims=True)
    A=np.array([r.choice(arms,p=p) for p in P]); Y=(r.random(n)<expit(.5*V+.75*V*W+.4*A))*1.
    w=np.where(np.arange(n)%5==0,0,r.uniform(.5,2,n)) if case=="weights0" else np.ones(n); cl=np.arange(n)//6
    f=M.pd.DataFrame(dict(Y=Y,A=A,V=V,W=W,wt=w,cl=cl))
    for j in range(len(arms)): f[f"p{j}"]=P[:,j]
    kw=dict(weights="wt",mechanism_law="target") if case=="weights0" else dict(id="cl") if case=="cluster" else {}
    R=DRTMLE(outcome_learner=glm(),treatment_learner=glm(),cross_fit=False,simultaneous=False,estimands=("ey","ate"),random_state=0,g_bounds=(.01,.99),tol=1e-12,max_iter=500,**red("t40")).fit(f,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={int(k):f"p{j}" for j,k in enumerate(arms)},**kw).single()
    q=np.asarray(R.nuisance.outcome.predictions if hasattr(R.nuisance.outcome,"predictions") else 0)
    X=np.column_stack([V,W]); D=np.column_stack([(A==k)*1. for k in arms[1:]]+[X]); m=glm().fit(D,Y,sample_weight=w); o={};ic={}
    for j,k in enumerate(arms):
        q=m.predict_proba(np.column_stack([np.full(n,float(k==z)) for z in arms[1:]]+[X]))[:,1]; h=(A==k)/P[:,j]
        e=brentq(lambda e:np.sum(w*h*(Y-expit(logit(q)+e/P[:,j]))),-3,3,xtol=1e-15); qs=expit(logit(q)+e/P[:,j]); o[k]=np.average(qs,weights=w); ic[k]=w/w.mean()*(qs+h*(Y-qs)-o[k])
    g=[]; 
    for nm,est in R.estimates.items():
        c=[(o[k],ic[k]) for k in arms]+[(o[a]-o[b],ic[a]-ic[b]) for a in arms for b in arms if a!=b]
        v,cc=min(c,key=lambda t:abs(est.psi-t[0])); se=np.sqrt(np.var(cc)/n) if case!="cluster" else np.sqrt(np.sum(np.bincount(cl,weights=cc-cc.mean())**2))/n
        g.append((abs(est.psi-v),np.max(abs(est.influence_curve-cc)),est.plugin_std_error/se))
    G=np.array(g); print(case,len(arms),"max psi gap %.1e curve gap %.1e SE ratio %.4f-%.4f"%(G[:,0].max(),G[:,1].max(),G[:,2].min(),G[:,2].max()),R.extra["drtmle"].guard_in_force)
