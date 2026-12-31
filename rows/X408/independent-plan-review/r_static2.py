"""Static treated arm, hazard engine, full samples: does the standard error of the total keep its size in other ordinary settings? Seed 408996."""
from routes import *
def data(i,n=600,pa=.5,heavy=False,vis=2,h=.5):
    g=np.random.default_rng([408996,i]); w=np.repeat([0,1],n//2); a=(g.random(n)<pa).astype(int); al=np.ones(n,bool); D={"W":w,"A":a}; P=g.random(n)<.5
    for k in range(vis):
        p1=1. if k==vis-1 else h; e=al&(g.random(n)<np.where(a==1,p1,.15)); al&=~e
        D[f"P{k+1}"]=(~al&P).astype(int); D[f"Q{k+1}"]=(~al&~P).astype(int); D[f"E{k+1}"]=(~al).astype(int)
    d=pd.DataFrame(D); d["wt"]=np.exp(g.normal(size=n)*1.) if heavy else 1.; return d
S={"base":({},{}),"pA=.8":(dict(pa=.8),{}),"weights":(dict(heavy=True),{}),"3 visits":(dict(vis=3),{}),"deep tree":({},dict(outcome_learner=DecisionTreeClassifier(max_depth=None,min_samples_leaf=1,random_state=1))),
 "logistic":({},dict(outcome_learner=LogisticRegression())),"logistic C=1e6":({},dict(outcome_learner=LogisticRegression(C=1e6,max_iter=5000))),"5 folds":({},dict(n_folds=5)),"arm 0/1 swapped":({},{}),"iterated mean":({},{}),"one-step":({},dict(targeting="one_step"))}
for k,(a,b) in S.items():
    v=[]
    for i in range(6):
        d=data(i,**a); K=3 if k=="3 visits" else 2
        reg=one
        if k.startswith("arm"): d["A"]=1-d.A; reg={"rule":0,"ctl":1}
        kw=dict(b); 
        if a.get("heavy"): kw["weights"]="wt"
        try:
            r=seeded(d,"iterated_mean" if k=="iterated mean" else "hazard",regimens=reg,**kw)
            with proto.setting("off"): e=total(r,k=K)
            v.append((e.psi,e.plugin_std_error,e.inference,bool(r.converged)))
        except Exception as x: v.append((type(x).__name__,str(x)[:70]))
    print(k,*["%.6f/%.1e/%s/%s"%(z[0],z[1],z[2][:9],z[3]) if len(z)==4 else z for z in v[:6]],flush=True)
