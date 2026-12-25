"""probe.py on the discrete law F of X338 (S, W, L2, A binary or three-valued), every nuisance a cell mean."""
import sys; A=sys.argv[:]
src=open("/home/user/cleverly-beta-plans/rows/X338/evidence/exact.py").read()
ns={"__name__":"x"}; a0=[a for a in A if a.startswith("a0=")]; sh=[a for a in A if a.startswith("sh=")]
sys.argv=["x","/home/user/cleverly-tmle/src",A[5],a0[0][3:],sh[0][3:],A[6],A[7]]; exec(src.split("def one(s)")[0],ns)
sys.argv=A; exec(open("/home/user/cleverly-beta-plans/rows/X340/evidence/probe.py").read().split('if __name__')[0])
_law=ns["law"]; C,Rg,mean=ns["C"],ns["R"],ns["mean"]
def law(n,g,plan=None): return _law(n,g),None
R=dict(outcome="Y",treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]])
def fit(d,b,s):
    E=LTMLE if eng=="tmle" else SDR
    return E(P,reference="never",g_bounds="auto" if b=="auto" else (float(b),1.),n_folds=folds,outcome_learner=C(),pseudo_learner=Rg(),treatment_learner=C(),simultaneous=False,random_state=s).fit(d,**R)
if __name__=="__main__":
    m=lambda v:.8*mean(0,v)+.2*mean(1,v); T={"never":m(0),"always":m(1)}; T["ate"]=T["always"]-T["never"]
    with ProcessPoolExecutor(J) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=2) for a in z])
    D["t"]=D.k.map(T); D["cfg"]=" ".join(A[2:7]+[f"{a}={b}" for a,b in kw.items() if a!="jobs"]); D.to_parquet(out)
