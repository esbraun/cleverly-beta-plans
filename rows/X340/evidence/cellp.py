"""probe.py on law D: S~B(p); both visits treat with probability g1 when S=1, .6 when S=0; every nuisance a cell mean.  keys: p g1"""
import sys; A=sys.argv[:]
src=open("/home/user/cleverly-beta-plans/rows/X338/evidence/exact.py").read()
ns={"__name__":"x"}; sys.argv=["x","/home/user/cleverly-tmle/src",A[5],"0","0",A[6],A[7]]; exec(src.split("def pl(")[0],ns)
sys.argv=A; exec(open("/home/user/cleverly-beta-plans/rows/X340/evidence/probe.py").read().split('if __name__')[0])
p=float(kw["p"]); g1=float(kw["g1"]); C,Rg=ns["C"],ns["R"]
pl=lambda s,a:expit(-.2+.6*s+.8*a); py=lambda s,a,l,b:expit(-.5+.5*s+.4*a+.5*b+.6*l)
def law(n,g,plan=None):
    S=(g.random(n)<p).astype(int); q=np.where(S==1,g1,.6); a=(g.random(n)<q).astype(int); l=(g.random(n)<pl(S,a)).astype(int); b=(g.random(n)<q).astype(int)
    return pd.DataFrame(dict(S=S,A1=a,L2=l,A2=b,Y=(g.random(n)<py(S,a,l,b)).astype(int))),None
R=dict(outcome="Y",treatment=["A1","A2"],baseline=["S"],time_varying=[[],["L2"]])
def fit(d,b,s):
    return (LTMLE if eng=="tmle" else SDR)(P,reference="never",g_bounds="auto" if b=="auto" else (float(b),1.),n_folds=folds,outcome_learner=C(),pseudo_learner=Rg(),treatment_learner=C(),simultaneous=False,random_state=s).fit(d,**R)
if __name__=="__main__":
    m=lambda v:sum(w*sum((pl(s,v) if l else 1-pl(s,v))*py(s,v,l,v) for l in (0,1)) for s,w in ((0,1-p),(1,p))); T={"never":m(0),"always":m(1)}; T["ate"]=T["always"]-T["never"]
    with ProcessPoolExecutor(J) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=2) for a in z])
    D["t"]=D.k.map(T); D["cfg"]=" ".join(["D"]+A[3:7]+[f"{a}={b}" for a,b in kw.items() if a!="jobs"]); D.to_parquet(out)
