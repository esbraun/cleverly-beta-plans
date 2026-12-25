"""Does few_deciding_units_plugin hide constant_arm_cell_plugin in a clustered fit (what a refit is)?"""
import os,sys; os.environ["OMP_NUM_THREADS"]="1"; sys.path.insert(0,"/tmp/x336")
from pilot import *
import warnings; warnings.filterwarnings("ignore")
for K in (2,6):
    rng=np.random.default_rng(3); psu=np.repeat(np.arange(40),25); n=len(psu); v=(psu<K)*1.
    w=rng.normal(size=n); a=rng.binomial(1,.5,n); y=rng.binomial(1,expit(.4*w-.2+.5*a)); y[(v==1)&(a==0)]=1
    f=pd.DataFrame(dict(Y=y,A=a,V=v,W=w,psu=psu))
    d=lambda a,V:np.column_stack([np.ones(len(V)),np.full(len(V),a),np.asarray(V["V"],float),a*np.asarray(V["V"],float)])
    r=TMLE(msm=MSM(design=d,terms=("1","a","v","av"),design_kind="known"),estimands=["msm"],cross_fit=False,outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),random_state=0).fit(CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["W","V"],id="psu")).single()
    for k,e in r.estimates.items():
        print(K,k,e.inference,e.design_status,"unread loads",[p.design.unestimable_shares(p.coefficients)[0] for p in e.deciding],"n unread",[len(p.design.unread) for p in e.deciding])
