"""X444 scratch-only route probes. Run with scratch source and BASE tests."""
from frequency import *
import cleverly
from cleverly.longitudinal import estimator as engine, DynamicRegimen, SDR, SequentialIPW
from cleverly.interventions import Incremental, Shift, Stochastic
from tests.unit.test_gformula_policy_tilt import drawn,share_of
from cleverly.estimators.serialize import dumps,loads
assert "scratch" in engine.__file__
warnings.simplefilter("ignore")
d=sample(0,8,1)
q=drawn(lambda h:share_of(.25,h),"q")
t=Incremental(2.)
original=engine._follow_arms
def prefix(data,fits):
    if data.cluster is None: return ()
    masks=[]
    for f in fits:
        r=f.regimen
        def kind(i):
            if isinstance(r,DynamicRegimen):
                if r.is_mtp(i) or r.is_tilt(i): return "natural"
                if f.policy and f.policy[i-1] is not None: return "draw"
            return "fixed"
        if not any(kind(i)=="fixed" for i in range(1,f.horizon+1)): continue
        keep=np.ones(data.n,bool)
        a=assignment_matrix(f.assignment,data.n,data.n_times)
        for j in range(f.horizon):
            p=f.policy[j] if f.policy else None
            if kind(j+1)=="natural":
                keep &= data.node_present(j+1)
            elif p is not None:
                codes=np.nan_to_num(data.node_codes(j+1),nan=0.).astype(int)
                keep &= p[np.arange(data.n),codes]>0
            else:
                keep &= data.treatment[:,j]==a[:,j]
            masks.append(keep & data.uncensored_through(j))
    return tuple(masks)
from cleverly.longitudinal.data import assignment_matrix
from cleverly.msm import MSM
from sklearn.linear_model import LogisticRegression
def matrix(label,horizon,frame):
    return np.column_stack((np.ones(len(frame)),np.full(len(frame),float(label=="p"))))
def run(label,df=d,plans=None,cls=LTMLE,options=None,**extra):
    print(label)
    try:
        settings=dict(base,n_folds=1,pseudo_learner=GLM())
        settings.update(options or {})
        if cls.__name__=="ParametricGFormula":
            for item in ("pseudo_learner","n_folds"): settings.pop(item)
        if cls==SequentialIPW:
            for item in ("pseudo_learner","outcome_learner","n_folds"): settings.pop(item)
        spec=plans or dict(p=(1,q))
        ps={k:DynamicRegimen(k,v) for k,v in spec.items()}
        for fn in (original,prefix):
            engine._follow_arms=fn
            obj=cls(ps,**settings)
            r=obj.fit(df,**roles,**extra)
            for k,e in r.estimates.items():
                print(fn.__name__,k,e.effective_clusters,e.reference_df,e.inference,
                      round(e.psi,7),e.supplies_inference)
        if label=="folds":
            b=obj.refit(r.data).estimates["ey_regimen[p]"]
            print("refit",b.psi,b.effective_clusters,b.reference_df)
        if label=="repeat":
            print("splits",[(x.estimates["ey_regimen[p]"].effective_clusters,
                             x.estimates["ey_regimen[p]"].reference_df) for x in r._repeats])
        if label=="tilt":
            a=loads(dumps(r)).estimates["ey_regimen[p]"]
            print("stored",a.effective_clusters,a.reference_df,a.ci)
        if label=="dose":
            f=next(iter(r.fits.values()))
            print("ratio",f.node_ratio.shape,np.min(f.node_ratio[:,1]),np.max(f.node_ratio[:,1]))
    except Exception as ex: print(type(ex).__name__,str(ex)[:235].rstrip())
run("policy")
run("tilt",plans=dict(p=(1,t)),cls=IPSI)
run("folds",options=dict(n_folds=5))
run("repeat",options=dict(n_folds=5,repeats=3))
run("zero",d.assign(w=(d.g!=0).astype(float)),weights="w")
run("weight",d.assign(w=np.where(d.g==0,2.,1.)),weights="w")
run("reverse",d.assign(B=(d.g%5<2).astype(int)),dict(p=(q,1)))
run("all",plans=dict(p=(q,q)))
run("constant",d.assign(Y=1))
run("contrast",plans=dict(p=(1,q),r=(0,q)),options=dict(reference="r"))
run("MSM",plans=dict(p=(1,q),r=(0,q)),options=dict(msm=MSM(design=matrix,terms=("intercept","arm"),link="identity",design_kind="known"),reference=None))
run("strata",strata="W")
run("SDR",cls=SDR)
run("IPW",cls=SequentialIPW)
run("shuffle",d.sample(frac=1,random_state=seed).reset_index(drop=True))
x=d.assign(C1=(d.g>=2).astype(int),C2=(d.g>=2).astype(int))
x.loc[x.g<2,["L","B","Y"]]=np.nan
run("censored",x,censoring=["C1","C2"],options=dict(censoring_learner=LogisticRegression()))
rng=np.random.default_rng([seed,76,1,1])
dose=d.assign(B=rng.normal(size=len(d)))
run("dose",dose,dict(p=(1,Shift(.2,cap=None))),continuous_treatment=["B"],
    options=dict(ratio="classifier",treatment_learner=LogisticRegression()))
run("density",dose,continuous_treatment=["B"])
def no_mid(h): return np.tile([.4,0.,.6],(len(h),1))
z=Stochastic(no_mid,"outer",density_kind="known")
tri=d.assign(B=d.g%3)
run("structural",tri,dict(p=(1,z)))
run("drawn_zero",tri,dict(p=(q,z)))

run("fixed",plans=dict(p=(1,1)))
run("stochastic_vs_fixed",plans=dict(p=(q,q),r=(1,1)),options=dict(reference="r"))
run("large",plans=dict(p=(1,Incremental(500.))),cls=IPSI)
run("dose_only",dose.assign(A=rng.normal(size=len(d))),dict(p=(Shift(.1,cap=None),Shift(.2,cap=None))),
    continuous_treatment=["A","B"],options=dict(ratio="classifier",treatment_learner=LogisticRegression()))
run("tiny",tri,dict(p=(1,Stochastic(lambda h:np.tile([.4,1e-12,.6-1e-12],(len(h),1)),"tiny",density_kind="known"))))
run("rescale",d.assign(Y=5+10*d.Y),family="gaussian")
from cleverly.longitudinal import ParametricGFormula
run("gformula",plans=dict(p=(1,t),r=(1,q)),cls=ParametricGFormula,options=dict(n_draws=40))
run("guard",sample(0,2,1))
