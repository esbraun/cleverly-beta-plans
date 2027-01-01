import runpy,warnings,sys
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
t=runpy.run_path("tests/unit/test_constant_level.py")
from cleverly.longitudinal import LTMLE
from cleverly._model_scope import _row_support
from sklearn.linear_model import LinearRegression, LogisticRegression
def run(mode,n=600,seed=1,const=True,show=False):
    rng=np.random.default_rng(seed)
    a=rng.integers(2,size=n); w=(rng.random(n)<.3).astype(int); v=rng.normal(50,10,n)
    y=np.clip(rng.normal(5,1,n)+.02*(v-50),0,10)
    if const: y=np.where((a==1)&(w==1),5.,y)
    d=pd.DataFrame(dict(A=a,W=w,V=v,Y=y))
    f=np.float32 if "32" in mode else float
    g=w.astype(f); x=v.astype(f)
    if mode.startswith("std"):
        g=(g-g.mean())/g.std(); x=(x-x.mean())/x.std()
    if mode.startswith("prec"):   # centred interaction stored as its own rounded column
        k=int(mode[4:]); g=np.round((g-g.mean())/g.std(),k); x=np.round((x-x.mean())/x.std(),k)
    gx=g*x
    if mode.startswith("prec"): gx=np.round(gx,k)
    if mode.startswith("dec"):  # each column rounded on export, group coded 0/1
        k=int(mode[3:]); x=np.round((x-x.mean())/x.std(),k); gx=g*x
    d["G"]=g.astype(float); d["X"]=x.astype(float); d["GX"]=gx.astype(float)
    names=("b","a","g","x","gx","ag","ax","agx")
    def design(l,time,h):
        A=np.full(len(h),float(l=="always")); g,x,gx=(h[c].to_numpy(float) for c in("G","X","GX"))
        return np.c_[np.ones(len(h)),A,g,x,gx,A*g,A*x,A*gx]
    msm=t["MSM"](design=design,terms=names,design_kind="known",link="identity")
    r=LTMLE({"always":1,"never":0},n_folds=1,random_state=0,outcome_learner=LinearRegression(),
      treatment_learner=LogisticRegression(),q_bounds=(-1.,12.),msm=msm).fit(d,treatment=["A"],baseline=["G","X","GX"],outcome="Y")
    X=np.stack([design(k,1,d) for k in("always","never")],1)
    G=_row_support(X,np.ones(n),np.ones((n,2)),np.ones((n,2)))[0]
    return {k:(r.estimates[f"msm_regimen[{k}]"]) for k in names}, len(np.unique(G)), np.linalg.cond(X.reshape(-1,8))
if __name__=="__main__":
  for m in ("raw","raw32","std","std32","dec4","prec12","prec8","prec6","prec4"):
    e,b,c=run(m)
    print(m,"blocks",b,"cond %.0f"%c,"held",[k for k in e if not e[k].supplies_inference],"agx",round(e["agx"].psi,4),e["agx"].ci if e["agx"].supplies_inference else None)
