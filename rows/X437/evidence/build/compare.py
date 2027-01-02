"""Run once per tree. Hash raw doubles including both endpoints and influence curves."""
from probe import *
import hashlib,json
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.msm import MSM
from cleverly.interventions import Static, LearnedRule, Shift
from cleverly.riesz import DirectRiesz

def design(a,w):
    return np.column_stack([np.ones(len(w)),np.full(len(w),float(a))])

def digest(e):
    try: interval=[e.std_error,*e.ci]; reason=None
    except Exception as err: interval=[]; reason=(type(err).__name__,str(err))
    raw=np.asarray([e.psi,e.variance,*interval,*e.influence_curve],dtype="<f8").tobytes()
    return hashlib.sha256(raw).hexdigest(),str(e.inference),str(e.support),reason

def cases():
    for name,cls,k,opt,decl in [
        ("binary",TMLE,2,{},{}),("multi",TMLE,3,{},{}),
        ("CTMLE",CTMLE,3,{},{}),("OAT",CTMLE,2,dict(strategy="oat",estimands=["ate"]),{}),
        ("DR",DRTMLE,2,dict(estimands=["ate"]),{}),("IPTW",AdaptiveIPTW,2,{},{}),
        ("one_step",AdaptiveIPTW,2,dict(form="one_step"),{}),
        ("Riesz",RieszTMLE,2,dict(cross_fit=True,n_folds=5,estimands=["ate"]),{}),("direct",RieszTMLE,2,dict(representer=DirectRiesz(),cross_fit=True,n_folds=5,estimands=["ate"]),{}),
        ("cv",TMLE,2,dict(cv_evaluation=True,cross_fit=True,n_folds=5,estimands=["ate"]),{}),
        ("stack",TMLE,3,dict(cross_fit=True,n_folds=5,repeats=2),{}),
        ("strata",TMLE,3,{},dict(strata=["S"])),
        ("cluster",TMLE,2,{},dict(id="G")),
        ("reference",TMLE,3,dict(reference=2),{}),
        ("MSM",TMLE,3,dict(msm=MSM(design=design,terms=("base","arm"),design_kind="known")),{}),
        ("modifier",TMLE,2,dict(effect_modification=EffectModification(Linear(("S",)),Modifiers(("S",),domains={"S":(0.,1.)}))),{}),
        ("regimes",TMLE,3,dict(interventions=[Static(0),Static(1)]),{}),
        ("policy",TMLE,3,dict(policies=[Shift(1,cap=2)],estimands=["ey_policy"]),dict(treatment_kind="discrete")),
        ("learned",TMLE,2,dict(learned_rule=LearnedRule(),cross_fit=True,n_folds=5,cv_evaluation=True),{}),
        ("delta",TMLE,2,dict(missingness_learner=LogisticRegression()),dict(delta="D")),
        ("bootstrap",TMLE,2,dict(n_bootstrap=5),{}),
    ]:
        for mode in ("none","positive","scattered"):
            x=frame(k)
            x["wt"]=1+np.arange(len(x))%3
            if mode=="scattered": x.loc[::13,"wt"]=0
            if "id" in decl: x["G"]=np.arange(len(x))%50
            if "delta" in decl:
                x["D"]=(np.arange(len(x))%7!=0).astype(int)
                x.loc[x.D==0,"Y"]=np.nan
            a=args(**decl)
            if mode=="none": del a["weights"]
            yield name,mode,cls,x,a,opt
if __name__=="__main__":
    for name,mode,cls,x,a,opt in cases():
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try:
                z=engine(cls,**opt).fit(x,**a).single()
                out={key:digest(e) for key,e in z.estimates.items()}
            except Exception as err:
                out=[type(err).__name__,str(err)]
            print(json.dumps([name,mode,out,[(i.category.__name__,str(i.message)) for i in w]],sort_keys=True),flush=True)
