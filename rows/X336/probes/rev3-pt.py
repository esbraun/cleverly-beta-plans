"""Zero design variance next to rounding: the certainty level read as a curve point / in other bases."""
import os,sys; os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["/tmp/x336rev2","/tmp/x336"]
from pilot import *
import warnings; warnings.filterwarnings("ignore")
def run(seed,wts):
    rng=np.random.default_rng(seed); psu=np.repeat(np.arange(G),PER); n=len(psu); v=(psu<8)*1.
    st=np.where(psu<8,psu,8+(psu-8)//2); cols=[np.where(psu==g,0.,np.where(st==st[g*PER],2.,1.)) for g in range(8,G)]
    wt=np.exp(rng.normal(size=n)*.5) if wts else np.ones(n)
    x,w=rng.uniform(-1,1,n),rng.normal(size=n); a=rng.binomial(1,.4,n)
    y=.5*w+.3*x+.2*v+a*(.4+.5*v+.6*x+.5*w)+rng.normal(size=n)
    f=pd.DataFrame(dict(Y=y,A=a,V=v,X=x,W=w,p1=.4,p0=.6,st=st,psu=psu,wt=wt)); nm=[f"r{j}" for j in range(len(cols))]
    f=pd.concat([f,pd.DataFrame(np.column_stack(cols)*wt[:,None],columns=nm)],axis=1)
    des=ReplicateDesign(columns=tuple(nm),type="JKn",strata="st",rscales=(.5,)*(G-8))
    data=CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["W","V","X"],weights="wt",replicates=des,treatment_probabilities={1:"p1",0:"p0"},mechanism_law="target",id="psu")
    d=lambda a,V:np.column_stack([np.ones(len(V)),np.full(len(V),a),np.asarray(V["V"],float),a*np.asarray(V["V"],float)])
    ind=lambda a,V:np.column_stack([(1-a)*(1-V["V"]),a*(1-V["V"]),(1-a)*V["V"],a*V["V"]]).astype(float)
    for name,dd,t,C in (("treatment",d,("1","a","v","av"),{"m01":[1,0,1,0],"m11":[1,1,1,1],"rd|V=1":[0,1,0,1],"rd|V=0":[0,1,0,0]}),("indicator",ind,("c00","c10","c01","c11"),{"c01":[0,0,1,0],"c11":[0,0,0,1],"rd|V=1":[0,0,-1,1]})):
        r=TMLE(msm=MSM(design=dd,terms=t,design_kind="known"),estimands=["msm"],cross_fit=False,outcome_learner=GLM(),treatment_learner=GLM(family="binomial"),random_state=0,q_bounds=(-14.,14.),outcome_by_arm=True).fit(data).single()
        E=r.estimates; L=list(E)
        for k,c in C.items():
            use=[i for i,z in zip(L,c) if z]; sg=[z for z in c if z]
            if len(use)>1:
                e=r.contrast(lambda t,sg=tuple(sg):sum(float(q)*t[j] for j,q in enumerate(sg)),use); print("weights" if wts else "equal",name,k,e.inference,"se %.1e"%np.sqrt(e.variance),"ref",e.reference_df,e.ci if e.supplies_inference else None)
        print("   coefficients",{i:(E[i].inference,E[i].reference_df) for i in L}); continue
        ds=0
        for k,c in C.items():
            c=np.array(c,float); S=ds.form.covariance(c); tot=ds.units.quadratic(c[None]).sum()
            print("weights" if wts else "equal",name,k,"tr S / c'Vc = %.1e"%(np.trace(S)/tot),"nu_c = %.2f"%ds.form.dfs(c[None])[0])
for s in (0,1):
  for w in (0,1): run(s,w)
