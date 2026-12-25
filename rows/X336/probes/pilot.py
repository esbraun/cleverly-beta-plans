"""Pilot of the study cells. usage: pilot.py R cell..."""
import os; os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys,time; sys.path.insert(0,"/tmp/x336")
from law import *
from scipy import stats
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE,LongitudinalData
from cleverly.learners import GLM
from multiprocessing import Pool
G,PER=80,25
FILL=(7,)*8
def base(rng,thin):
    """80 PSUs of 25; `thin` rows of V in PSUs drawn at random, 10 a PSU."""
    psu=np.repeat(np.arange(G),PER); n=len(psu); v=np.zeros(n); hold=rng.permutation(G)[:len(thin)]
    if thin is FILL: hold=(2*rng.permutation(G//2)[:4][:,None]+np.arange(2)).ravel()
    for g,c in zip(hold,thin): v[rng.choice(np.flatnonzero(psu==g),c,replace=False)]=1
    return psu,n,v
def reps(kind,psu,rng):
    st=psu//2
    if kind=="JK1": return np.column_stack([np.where(psu==g,0.,G/(G-1)) for g in range(G)]),dict(type="JK1")
    if kind=="JKn": return np.column_stack([np.where(psu==g,0.,np.where(st==g//2,2.,1.)) for g in range(G)]),dict(type="JKn",strata="st")
    if kind=="BRR":
        from scipy.linalg import hadamard
        H=hadamard(64)[:, 1:G//2+1]; return np.column_stack([np.where((psu%2==0)==(H[r][st]>0),2.,0.) for r in range(64)]),dict(type="BRR",strata="st")
    if kind=="boot":
        h=np.arange(G)//4; R=200; M=np.zeros((G,R))
        for k in range(G//4): M[4*k:4*k+4]=rng.multinomial(3,[.25]*4,size=R).T*4/3
        return M[psu],dict(type="bootstrap",strata="h4")
def attach(f,kind,psu,rng,wt):
    M,kw=reps(kind,psu,rng); f=f.assign(psu=psu,st=psu//2,h4=psu//4,wt=wt)
    cols=[f"r{j}" for j in range(M.shape[1])]
    return pd.concat([f,pd.DataFrame(M*np.asarray(wt)[:,None],columns=cols)],axis=1),ReplicateDesign(columns=tuple(cols),**kw)
SEVEN=(10,10,9,8,7,6,5)
def fit(cell,seed):
    rng=np.random.default_rng([77,seed]); kind=cell.split("_")[1]
    if cell.startswith("proj") or cell.startswith("msm") or cell.startswith("jack") or cell.startswith("refit"):
        psu,n,v=base(rng,FILL if "fill" in cell else SEVEN if "dense" not in cell else [12]*G); x,w=rng.uniform(-1,1,n),rng.normal(size=n)
        a=rng.binomial(1,.4,n); u=rng.normal(0,.5,G)[psu]; y=.5*w+.3*x+.2*v+a*(.4+.5*v+.6*x+.5*w+u)+rng.normal(size=n)
        wt=np.exp(rng.normal(0,.4,n)) if kind=="JKn" else np.ones(n)
        f=pd.DataFrame(dict(Y=y,A=a,V=v,X=x,W=w,p1=.4,p0=.6))
        f,des=attach(f,"JK1" if kind=="none" else kind,psu,rng,wt)
        kw=dict(outcome="Y",treatment="A",covariates=["W","V","X"],treatment_probabilities={1:"p1",0:"p0"},mechanism_law="target")
        o=dict(outcome_learner=GLM(),treatment_learner=GLM(family="binomial"),random_state=0,q_bounds=(-14.,14.),outcome_by_arm=True)
        if cell.startswith("proj_") and cell.endswith("_score"):
            r=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","V","X"),weights="wt",replicates=des,treatment_probabilities={1:"p1",0:"p0"},mechanism_law="target")).identify(ConditionalContrast(Modifiers(["V"]),model=Linear(["V"]))).assess_score("V",computed_from=["V"],score_kind="external",n_folds=5,**o)
            p=v.mean(); return r.estimates,{"calibration[V]":.5,"risk_difference":p-2*p*.9+(.4+.5*p)**2}
        if cell.startswith("proj"):
            r=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","V","X"),weights="wt",replicates=des,treatment_probabilities={1:"p1",0:"p0"},mechanism_law="target")).identify(ConditionalContrast(Modifiers(["V"]),model=Linear(["V"]))).estimate(n_folds=5,**o)
            # E[tau|V]: x,w,u are mean zero
            return r.estimates,{"cate_projection[V]":.5,"cate_projection[(intercept)]":.4}
        d=lambda a,V:np.column_stack([np.ones(len(V)),np.full(len(V),a),np.asarray(V["V"],float),a*np.asarray(V["V"],float)])
        ex={}
        if cell.startswith("jack"): kw.update(id="psu"); ex=dict(cluster_variance="jackknife")
        else: kw.update(weights="wt",replicates=des)
        if cell.startswith("refit"): ex=dict(replicate_variance="refit",cross_fit=False)
        r=TMLE(msm=MSM(design=d,terms=("1","a","v","av"),design_kind="known"),estimands=["msm"],n_folds=5,**(o|ex)).fit(CausalData.from_frame(f,**kw)).single()
        return r.estimates,{"msm[av]":.5,"msm[v]":.2,"msm[a]":.4}
    if cell.startswith("ltmle"):
        psu,n,v=base(rng,(10,)*9); w=rng.normal(size=n); a1=rng.binomial(1,.5,n); u=rng.normal(0,.4,G)[psu]
        l=.4*a1+.4*w+rng.normal(size=n); a2=rng.binomial(1,.5,n)
        y=.4*w+.4*l+.2*v+(a1+a2)*(.3+.3*v+.3*w+.5*u)+rng.normal(size=n)
        f=pd.DataFrame(dict(W=w,V=v,A1=a1,L=l,A2=a2,Y=y)); f,des=attach(f,kind,psu,rng,np.ones(n))
        def D(label,h,fr):
            vv=np.asarray(fr["V"],float); q=float(label=="always"); return np.column_stack([np.ones_like(vv),np.full_like(vv,q),vv,q*vv])
        r=LTMLE(regimens={"never":0,"always":1},msm=MSM(design=D,terms=("1","d","v","dv"),design_kind="known",link="identity"),outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(family="binomial"),n_folds=5,random_state=0,simultaneous=False,q_bounds=(-14.,14.)).fit(LongitudinalData.from_frame(f,outcome="Y",treatment=["A1","A2"],baseline=["W","V"],time_varying=[[],["L"]],weights="wt",replicates=des))
        return r.estimates,{"msm_regimen[dv]":.6,"msm_regimen[v]":.2}
def one(x):
    cell,seed=x
    try: e,t=fit(cell,seed)
    except Exception as ex: return [(cell,"RAISED "+type(ex).__name__+str(ex)[:80],0,0,0,0,0)]
    out=[]
    for k,tr in t.items():
        v=e[k]; b=v.psi-tr; se=np.sqrt(v.variance)
        df=v.reference_df if v.reference_df is not None else np.inf
        out.append((cell,k,b,se,df,v.supplies_inference,abs(b)<=(v.ci[1]-v.ci[0])/2 if v.supplies_inference else False))
    return out
if __name__=="__main__":
    t0=time.time(); R=int(sys.argv[1]); cs=sys.argv[2:]
    with Pool(4) as p: rows=sum(p.imap_unordered(one,[(c,s) for c in cs for s in range(int(os.environ.get("OFF",0)),int(os.environ.get("OFF",0))+R)],4),[])
    d=pd.DataFrame(rows,columns="cell est err se df shown cov".split())
    g=d.groupby(["cell","est"]).agg(n=("err","size"),bias=("err","mean"),sd=("err","std"),rms=("se",lambda x:np.sqrt(np.mean(x**2))),df=("df","median"),shown=("shown","mean"),cov=("cov","sum")); g["ratio"]=g.rms/g.sd; g["cov"]=g["cov"].astype(float)/(g.shown*g.n).astype(float).replace(0,np.nan); g["lo"]=g["cov"]-2.576*np.sqrt(g["cov"]*(1-g["cov"])/g.n); g["hi"]=2*g["cov"]-g.lo
    print(os.environ.get("PYTHONPATH","main"),round(time.time()-t0),"s"); print(g.round(3).to_string())
