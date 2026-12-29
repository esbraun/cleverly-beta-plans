import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Incremental, Static, Rule, Stochastic
from ref import added
def run(seed,miss,wt,cf,kind,L=2,n=1500):
    r=np.random.default_rng(seed); X=r.choice(4,n,p=r.dirichlet(np.ones(4)*2)); V=r.normal(size=n)
    pa=r.uniform(.03,.6,(4,L)); pa/=pa.sum(1,keepdims=True); A=np.array([r.choice(L,p=pa[x]) for x in X])
    ry=np.exp(r.uniform(np.log(.004),np.log(.6),(4,L))); Y=r.binomial(1,ry[X,A]).astype(float)
    f=pd.DataFrame({"A":A,"V":V,**{f"X{j}":(X==j)*1. for j in(1,2,3)}})
    if miss: Y=np.where(r.random(n)<np.where(A==1,.6,.9)-.1*(X==1),Y,np.nan)
    f["Y"]=Y
    if miss: f["D"]=(~np.isnan(Y)).astype(int)
    if wt: f["w"]=r.uniform(.3,2,n)
    lr=make_pipeline(PolynomialFeatures(2,interaction_only=True),LogisticRegression(C=50,max_iter=800))
    d=lambda h:np.where(np.asarray(h["X1"])==1,0.,1.)
    sp=r.uniform(.05,.95,4)
    def st(h):
        x=np.asarray(h["X1"])+2*np.asarray(h["X2"])+3*np.asarray(h["X3"]); q=sp[x.astype(int)]
        o=np.zeros((len(q),L)); o[:,1]=q;o[:,0]=1-q; return o
    iv=dict(rule=[Static(1),Rule(d,name="d",rule_kind="known")],stoch=[Static(1),Stochastic(st,"s",density_kind="known")],
            static=[Static(1),Static(0)],two=[Rule(d,name="d",rule_kind="known"),Stochastic(st,"s",density_kind="known")])
    kw=dict(interventions=iv[kind],estimands=None) if kind in iv else dict(incremental=[Incremental(1.),Incremental(3.)],estimands=None)
    if miss: kw["missingness_learner"]=LogisticRegression(C=50)
    m=TMLE(outcome_learner=lr,treatment_learner=LogisticRegression(C=50,max_iter=800),cross_fit=cf,calibrate_propensity=False,simultaneous=False,random_state=0,**kw)
    R=m.fit(f,outcome="Y",treatment="A",covariates=["X1","X2","X3","V"],**({"weights":"w"} if wt else {}),**({"delta":"D"} if miss else {})).single()
    e=[e for e in R.estimates.values() if e.components][0]
    N=R.nuisance; a1,a0=e.components; r1=a1._record
    x=X
    def ch(nm):
        if nm=="rule": c=d(f).astype(int); return np.eye(L)[c]
        if nm=="stoch": return st(f)
        return np.eye(L)[np.full(n,int(nm))]
    g=N.propensity.values
    b=r1.population.nodes[0].bounded
    names={"rule":("1","rule"),"stoch":("1","stoch"),"static":("1","0"),"two":("rule","stoch")}
    if kind in names:
        P=[ch(q) for q in names[kind]]
        # sign by which reference
        if not np.allclose(P[0],a1._record.chances[0]): P=P[::-1]
    else:
        gg=np.clip(g,.0,1);o=gg*np.array([1,3.]); P=[gg, o/o.sum(1,keepdims=True)]
        if not np.allclose(P[0],a1._record.chances[0]): P=P[::-1]
    print_c=max(abs(P[0]-a1._record.chances[0]).max(),abs(P[1]-a0._record.chances[0]).max())
    if print_c>1e-9: print('chance',kind,print_c)
    assert print_c<1e-3 #._record.chances[0]) and np.allclose(P[1],a0._record.chances[0])
    pi=N.missingness if miss else np.ones((n,L))
    Q=np.column_stack([N.outcome.arms[float(j)] for j in range(L)])
    res=r1.residuals[0]
    w=f["w"].to_numpy() if wt else np.ones(n); w=w/w.mean()
    raw=g*pi
    print_b=np.abs(b-raw).max()
    v,t,_=added([P[0]],[P[1]],[A],[b],[raw],([b],[b]),([raw],[raw]),Y,[Q],[Q],[res],[res],w,[np.ones(n,bool)],e.alpha)
    # remainder constant within cells given continuous V: compare to curve via residual only for known-policy fits
    rem=e.influence_curve-t
    fol=np.isnan(Y)|(t==0)
    return v,e._added,print_b,e.interval_scale,e.variance,e.support.label, rem
def job(a):
    kind,miss,wt,cf,s,L=a
    import io,contextlib
    try: v,ad,pb,sc,V,lab,_=run(s+100,miss,wt,cf,kind,L)
    except Exception as ex: return ("ERR",a,type(ex).__name__,str(ex)[:120])
    exp=v if sc=="skew_t" else 0
    return ("ok" if np.isclose(exp,ad,rtol=1e-7,atol=1e-16) else "DIFF",a,v,ad,pb,sc,lab)
if __name__=="__main__":
    import itertools, multiprocessing as mp
    J=[(k,m,w,c,s,L) for k in("static","rule","stoch","two","ipsi") for m,w,c in itertools.product((0,1),(0,1),(False,True)) for s in range(2) for L in(2,3) if not(L==3 and(m or k=="ipsi"))]
    with mp.Pool(4) as p: o=p.map(job,J,chunksize=2)
    import collections; print(collections.Counter(x[0] for x in o), "positive",sum(x[0]!="ERR" and x[3]>0 for x in o))
    for x in [x for x in o if x[0]!="ok"][:15]: print(x)
