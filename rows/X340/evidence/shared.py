"""Law with a strong shared covariate Z: levels have R>=.95, their difference does not. python shared.py OUT AMP N REPS G1 BOUND"""
import sys; out,amp,N,RP,G1,BD=sys.argv[1:]; amp=float(amp); G1=float(G1)
A=["x",out,"D","tmle","1",BD,N,RP,"5","p=.2","g1="+str(G1),"jobs=2"]
sys.argv=A[:]; exec(open("/home/user/cleverly-beta-plans/rows/X340/evidence/cellp.py").read().split("p=float(kw")[0])
p=.2; C,Rg=ns["C"],ns["R"]; pl=lambda s,a:expit(-.2+.6*s+.8*a)
def law(n,g,plan=None):
    S=(g.random(n)<p).astype(int); Z=(g.random(n)<.5).astype(int); q=np.where(S==1,G1,.6); a=(g.random(n)<q).astype(int); l=(g.random(n)<pl(S,a)).astype(int); b=(g.random(n)<q).astype(int)
    return pd.DataFrame(dict(S=S,Z=Z,A1=a,L2=l,A2=b,Y=amp*Z+.4*a+.5*b+.6*l+.5*S+g.normal(size=n))),None
R=dict(outcome="Y",treatment=["A1","A2"],baseline=["S","Z"],time_varying=[[],["L2"]]); fam="cont"
def fit(d,b,s): return LTMLE(P,reference="never",g_bounds=(float(b),1.),n_folds=1,outcome_learner=Rg(),pseudo_learner=Rg(),treatment_learner=C(),simultaneous=False,random_state=s).fit(d,**R)
one0=one
def one(s):
    o=one0(s); d,_=law(n,np.random.default_rng([340,seed0,s])); warnings.simplefilter("ignore"); f=fit(d,bound,s)
    c=f.contrast(lambda x:x[1]-x[0],["ey_regimen[never]","ey_regimen[always]"],name="d"); o[-1]["dst"]=c.inference; o[-1]["dlo"],o[-1]["dhi"]=(c.ci if c.inference=="influence_curve" else c.plugin_interval); return o
if __name__=="__main__":
    m=lambda v:sum(w*(amp*.5+.9*v+.6*pl(s,v)+.5*s) for s,w in ((0,1-p),(1,p))); T={"never":m(0),"always":m(1)}; T["ate"]=T["always"]-T["never"]
    with ProcessPoolExecutor(2) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=2) for a in z])
    D["t"]=D.k.map(T); D["cfg"]="shared"; D["R"]=D.se/(D.ser**2+D.B**2)**.5; D["c"]=(D.lo<=D.t)&(D.t<=D.hi); D["c0"]=(D.lo0<=D.t)&(D.t<=D.hi0)
    print(D.groupby("k").agg(n=("c","size"),share=("share","mean"),Rmed=("R","median"),R95=("R",lambda x:(x>=.95).mean()),cov=("c","mean"),ref=("c0","mean"))); print(D.st.value_counts().to_dict())
    e=D[D.k=="ate"].set_index("s"); L=D[D.k!="ate"].groupby("s").R.min(); both=L>=.95; print("both levels R>=.95:",both.mean(),"their derived contrast covers",((e.dlo<=e.t)&(e.t<=e.dhi))[both].mean(),"unclipped",e.c0[both].mean(),"derived status today",e.dst.value_counts().to_dict()); D.to_parquet(out)
