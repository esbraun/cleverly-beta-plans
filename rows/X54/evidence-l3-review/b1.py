import os,sys
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):os.environ[v]="1"
import warnings;warnings.simplefilter("ignore")
W=os.environ.get("WT","wt");sys.path.insert(0,W);sys.path.insert(0,os.environ.get("SRC",W)+"/src")
import numpy as np,pandas as pd,time
from joblib import Parallel,delayed
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as ds
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE
def model(link="identity"):
    def X(label,h,w):
        a=float(str(label)=="always");b=w["B"].to_numpy(float);n=len(w)
        return np.column_stack([np.ones(n),np.full(n,a),w["W1"].to_numpy(float),b,a*b])
    return MSM(design=X,terms=("1","A","W1","B","AB"),link=link,design_kind="known")
def addB(f,J,form,seed):
    r=np.random.default_rng([seed,77]);g=f[law.ID].to_numpy(int);n=len(f);k,x=form
    if k=="clusters": # subgroup in x clusters, 30% of their rows
        f["B"]=((g<x)&(r.uniform(size=n)<.3)).astype(float)
    elif k=="most": f["B"]=((g<x)&(r.uniform(size=n)<.9)).astype(float)
    elif k=="rate": f["B"]=(r.uniform(size=n)<x).astype(float)
    elif k=="icc":
        f["B"]=np.sqrt(x)*r.standard_normal(J)[g]+np.sqrt(1-x)*r.standard_normal(n)
    elif k=="pow": f["B"]=f["W1"]**x
    elif k=="half": f["B"]=((g<x)==(r.uniform(size=n)<.9)).astype(float)
    return f
def geff(f,link=None,rho=.0):
    g=f[law.ID].to_numpy(int);X=np.stack([model().design(l,2,f) for l in("never","always")],1)
    Z=X.reshape(-1,5);G=np.linalg.inv(Z.T@Z);L=np.einsum("icp,pq->icq",X,G)
    out=[]
    for rho in (0,.1,.3):
        h=np.stack([sum((1-rho)*np.bincount(g,weights=L[:,c,j]**2)+rho*np.bincount(g,weights=L[:,c,j])**2 for c in range(2)) for j in range(5)],1)
        out.append(h.sum(0)**2/(h**2).sum(0))
    return np.array(out)
def one(dn,J,fam,mech,form,sizes,seed):
    d=law.DESIGNS_BY_NAME[dn];f=addB(law.draw(d,J,sizes,seed),J,form,seed)
    c=law.columns(d);y=c.pop("outcome");c["baseline"]=["W1","W2","B"]
    e=ds.subject(d,J,fam,mech,reference=None,msm=model());e.regimens={"never":0,"always":1}
    try:r=e.fit(f,outcome=y,id=law.ID,**c)
    except Exception as x:return ("ERR",type(x).__name__,str(x)[:80])
    G=geff(f);out=[]
    for j,t in enumerate(("1","A","W1","B","AB")):
        q=r[f"msm_regimen[{t}]"]
        try:lo,hi=q.ci
        except Exception:lo=hi=np.nan
        out.append((q.psi,q.std_error,lo,hi,q.reference_df,q.estimand_floor,q.inference,G[:,j]))
    return out
def truth(dn):
    d=law.DESIGNS_BY_NAME[dn];x=y=0
    from tests.studies.few_cluster_longitudinal_msm import _key
    R={r.name:r for r in law.regimens(d)};m={}
    XX=np.zeros((4,4));XY=np.zeros(4)
    for a,nm in((0,"never"),(1,"always")):
        w1,_,ms,v=law.grid_values(d,R[nm]);w1=np.asarray(w1);w1=np.broadcast_to(w1,ms.shape).ravel() if w1.size!=ms.size else w1.ravel()
        g=v["mean"].ravel();ms=ms.ravel();D=np.column_stack([np.ones(w1.size),np.full(w1.size,a),w1])
        XX[:3,:3]+=D.T@(D*ms[:,None]);XY[:3]+=D.T@g
    b=np.linalg.solve(XX[:3,:3],XY[:3]);return np.r_[b,0,0]
def run(dn,J,fam,mech,form,sizes,R,s0=0):
    t0=time.time();T=truth(dn)
    o=Parallel(2)(delayed(one)(dn,J,fam,mech,form,sizes,s0+s) for s in range(R))
    bad=[x for x in o if x[0]=="ERR"];o=[x for x in o if x[0]!="ERR"]
    a=np.array([[ (z[2]<=T[j]<=z[3]) if np.isfinite(z[2]) else False for j,z in enumerate(x)] for x in o],float)
    plain=np.array([[z[6]=="influence_curve" for z in x] for x in o])
    est=np.array([[z[0] for z in x] for x in o]);se=np.array([[z[1] for z in x] for x in o]);ge=np.array([[z[7] for z in x] for x in o])
    fl=sorted({z[5] for x in o for z in x});df=np.median([[z[4] for z in x] for x in o],0)
    print(f"{dn} {fam} {mech} J={J} {form} {sizes} n={len(o)} lost={len(bad)} floors={fl} df={df} {time.time()-t0:.0f}s",flush=True)
    print("   cover",a.mean(0).round(3),"plain",plain.mean(0).round(2),"cov|plain",[round(a[plain[:,j],j].mean(),3) if plain[:,j].any() else None for j in range(5)],"bias",(est.mean(0)-T).round(3),"SEratio",(np.sqrt((se**2).mean(0))/est.std(0)).round(2),"G",*[str(np.median(ge[:,:,k],0).round(1)) for k in range(3)],flush=True)
    if bad:print("   ",bad[0])
    return o
if __name__=="__main__":
    x=one("k2_l2_none_end",10,"ltmle_cross_fitted","estimated",("clusters",2),"equal40",1)
    for z in x:print(z)
    run("k2_l2_none_end",10,"ltmle_cross_fitted","estimated",("clusters",2),"equal40",100)
