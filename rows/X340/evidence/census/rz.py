"""rz.py OUT n p g1 bound reps folds shard/K : law D, cross-fitted cell means, where a held-out follower can read a raw 0."""
import sys; out,n,p,g1,bd,reps,folds,sh=sys.argv[1:]; n=int(n);p=float(p);g1=float(g1);reps=int(reps);folds=int(folds);I,K=map(int,sh.split("/"))
sys.argv=["x","canonical-ltmle","1","/tmp/census/t1"]
src=open("/tmp/census/raw0.py").read().split('KEY[0]="noseam"')[0]; _s=(out,n,p,g1,bd,reps,folds,I,K); exec(src); out,n,p,g1,bd,reps,folds,I,K=_s
A=["x","/home/user/cleverly-tmle/src",bd,"0","0",str(n),str(reps)]; sys.argv=A
ns={"__name__":"x"}; exec(open("/home/user/plans/rows/X338/evidence/exact.py").read().split("def pl(")[0],ns); C,Rg=ns["C"],ns["R"]
from cleverly.longitudinal import LTMLE
from scipy.special import expit
pl=lambda s,a:expit(-.2+.6*s+.8*a); py=lambda s,a,l,b:expit(-.5+.5*s+.4*a+.5*b+.6*l)
def law(n,g):
    S=(g.random(n)<p).astype(int); q=np.where(S==1,g1,.6); a=(g.random(n)<q).astype(int); l=(g.random(n)<pl(S,a)).astype(int); b=(g.random(n)<q).astype(int)
    return pd.DataFrame(dict(S=S,A1=a,L2=l,A2=b,Y=(g.random(n)<py(S,a,l,b)).astype(int)))
def fit(d,b,f): return LTMLE({"never":(0,0),"always":(1,1)},reference="never",g_bounds=b,n_folds=f,outcome_learner=C(),pseudo_learner=Rg(),treatment_learner=C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["S"],time_varying=[[],["L2"]])
m=lambda v:sum(w*sum((pl(s,v) if l else 1-pl(s,v))*py(s,v,l,v) for l in (0,1)) for s,w in ((0,1-p),(1,p))); T={"never":m(0),"always":m(1)}; T["ate"]=T["always"]-T["never"]
rows=[]
for r in range(I,reps,K):
    d=law(n,np.random.default_rng([340,5,r])); EXTRA.clear(); REC.clear(); ALT.clear()
    try:
        fit(d,"auto" if bd=="auto" else (float(bd),1.),folds); X=list(EXTRA); EXTRA.clear(); ALT.clear(); fit(d,(1e-6,1.),1); U=list(EXTRA)
    except Exception as e: continue
    for x,u in zip(X,U):
        t=T["ate" if x[3].startswith("ate") else ("always" if "always" in x[3] else "never")]
        rows.append(dict(r=r,k="ate" if x[3].startswith("ate") else x[3][11:-1],R=x[4],Rs=x[5],Rc=x[6],nz=x[7],c=x[9]<=t<=x[10],u=u[9]<=t<=u[10],psi=x[8],se=x[11],su=u[11],t=t))
D=pd.DataFrame(rows); D["cfg"]=f"n={n} p={p} g={g1} b={bd} f={folds}"; D.to_parquet(f"{out}_{I}.parquet")
