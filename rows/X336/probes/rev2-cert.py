"""Level held by units whose multiplier is always 1 (certainty strata) or whose rscale is 0."""
import os,sys; os.environ["OMP_NUM_THREADS"]="1"; sys.path.insert(0,"/tmp/x336")
from pilot import *
import warnings; warnings.filterwarnings("ignore")
def run(kind,seed=0,idc=True):
    rng=np.random.default_rng(seed); psu=np.repeat(np.arange(G),PER); n=len(psu); v=(psu<8)*1.
    if kind!="fpc0" : 
        # 8 thin units = 8 singleton strata, never deleted; others in 36 pairs
        st=np.where(psu<8,psu,8+(psu-8)//2); cols=[np.where(psu==g,0.,np.where(st==st[g*PER],2.,1.)) for g in range(8,G)]
        kw=dict(type="JKn",strata="st",rscales=(.5,)*(G-8))
    else:
        st=psu//2; cols=[np.where(psu==g,0.,np.where(st==g//2,2.,1.)) for g in range(G)]
        kw=dict(type="JKn",strata="st",rscales=tuple([0.]*8+[.5]*(G-8)))
    x,w=rng.uniform(-1,1,n),rng.normal(size=n); a=rng.binomial(1,.4,n)
    y=.5*w+.3*x+.2*v+a*(.4+.5*v+.6*x+.5*w)+rng.normal(size=n)
    f=pd.DataFrame(dict(Y=y,A=a,V=v,X=x,W=w,p1=.4,p0=.6,st=st,psu=psu,wt=1.)); nm=[f"r{j}" for j in range(len(cols))]
    f=pd.concat([f,pd.DataFrame(np.column_stack(cols),columns=nm)],axis=1)
    des=ReplicateDesign(columns=tuple(nm),**kw)
    data=CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["W","V","X"],weights="wt",replicates=des,treatment_probabilities={1:"p1",0:"p0"},mechanism_law="target",id="psu")
    d=lambda a,V:np.column_stack([np.ones(len(V)),np.full(len(V),a),np.asarray(V["V"],float),a*np.asarray(V["V"],float)])
    for basis,dd,t in (("treatment-coded",d,("1","a","v","av")),("indicator",lambda a,V:np.column_stack([(1-a)*(1-V["V"]),a*(1-V["V"]),(1-a)*V["V"],a*V["V"]]).astype(float),("c00","c10","c01","c11"))):
        r=TMLE(msm=MSM(design=dd,terms=t,design_kind="known"),estimands=["msm"],cross_fit=False,outcome_learner=GLM(),treatment_learner=GLM(family="binomial"),random_state=0,q_bounds=(-14.,14.),outcome_by_arm=True).fit(data).single()
        print(kind,basis)
        for k,e in r.estimates.items(): print("  ",k,e.inference,"df",e.reference_df,"se",float(np.sqrt(max(e.variance,0))),"ci",e.ci if e.supplies_inference else None)
for k in ("singleton",):
    try: run(k)
    except Exception as ex: print(k,type(ex).__name__,str(ex)[:300])
