"""R for a working-model coefficient, by linearity, on law G of probe.py (DESIGN lin|soft|w=OMEGA) or law F (DESIGN strat).
python msmp.py OUT LAW tmle 1 BOUND N REPS SEED a0= sl=|sh= des= [om=]"""
import sys; A=sys.argv[:]; gl=A[2]=="F"
exec(open("/home/user/cleverly-beta-plans/rows/X340/evidence/exactp.py" if gl else "/home/user/cleverly-beta-plans/rows/X340/evidence/probe.py").read().split("if __name__==")[0])
from cleverly.msm import MSM
des=kw["des"]; om=float(kw.get("om",1))
def basis(w):
    if des=="strat": s=np.asarray(w.S,float); return np.column_stack([1-s,s])
    V=np.asarray(w.V,float)
    if des=="lin": return np.column_stack([np.ones(len(V)),V])
    s=expit(4*(V-.0)); return np.column_stack([1-s,s])
TT=("b0","b1","always:b0","always:b1")
def X(l,h,w): B=basis(w); t=float(str(l)=="always"); return np.column_stack([B,t*B])
def one(s):
    warnings.simplefilter("ignore"); d=law(n,np.random.default_rng([340,seed0,s]))[0]; o=[]
    def go(b): return LTMLE(P,reference=None,msm=MSM(design=X,terms=TT,design_kind="known"),g_bounds="auto" if b=="auto" else (float(b),1.),n_folds=1,outcome_learner=C() if gl else GLM(),pseudo_learner=Rg() if gl else GLM(),treatment_learner=C() if gl else GLM(),simultaneous=False,random_state=1).fit(d,**R)
    f,r=go(bound),go("1e-6"); m=f.repeats[0].msm_fits[0]
    Ls=np.einsum("jk,ick->icj",np.linalg.inv(m.projection.jacobian),np.asarray(m.model.weighted_design)); ads=[raw(x) for x in m.fits]
    for j,(k,e) in enumerate(f.estimates.items()):
        if j<2: continue
        z=r.estimates[k]; a=sum(Ls[:,c,j]*ads[c][0] for c in range(len(ads))); cu=np.asarray(e.influence_curve)
        o.append(dict(s=s,k=k[12:-1][-9:],psi=e.psi,se=cu.std(ddof=1)/n**.5,lo=e.plugin_interval[0],hi=e.plugin_interval[1],st=e.inference,share=max(x[1] for x in ads),ser=(cu+a).std(ddof=1)/n**.5,B=a.mean(),psi0=z.psi,se0=z.plugin_std_error,lo0=z.plugin_interval[0],hi0=z.plugin_interval[1]))
    return o
if __name__=="__main__":
    if gl: TR={f"always:b{i}":mean(i,1)-mean(i,0) for i in (0,1)}
    else:
        (d0,p0),(d1,p1)=[law(3_000_000,np.random.default_rng([9,1]),v) for v in P.values()]; b=np.linalg.lstsq(basis(d0),p1-p0,rcond=None)[0]; TR={f"always:b{i}":b[i] for i in (0,1)}
    with ProcessPoolExecutor(J) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=2) for a in z])
    D["t"]=D.k.map(TR); D["cfg"]=" ".join(["MSM"]+A[2:3]+A[5:7]+[f"{a}={b}" for a,b in kw.items() if a!="jobs"]); D.to_parquet(out)
