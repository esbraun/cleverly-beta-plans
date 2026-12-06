"""T1 options and C4 refusals: each option runs or refuses; refusals fire before any learner fit and
planned_fits raises the same refusal."""
import warnings, numpy as np
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import CausalStudy, PointTreatment, ATE, ATT, RiskRatio, CounterfactualMean, TMLEMethod, Targeting, CrossFitting, Inference, ModelSpec
from cleverly.exceptions import CleverlyError
from _law import *
FITS=[0]
class CLR(LogisticRegression):
    def fit(self,X,y,sample_weight=None): FITS[0]+=1; return super().fit(X,y,sample_weight=sample_weight)
class CLin(LinearRegression):
    def fit(self,X,y,sample_weight=None): FITS[0]+=1; return super().fit(X,y,sample_weight=sample_weight)
df=draw(1500,51); cd=draw(1500,52,"continuous")
def st(d=df,**dk): return CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV,**dk))
def case(name,est,d=df,dk={},ql=None,**kw):
    FITS[0]=0
    if callable(kw.get("method")):
        try: kw["method"]=kw["method"]()
        except CleverlyError as e:
            print(f"REFUSE {name}: at method construction {type(e).__name__}: {str(e)[:160]}"); return
    try: eff=st(d,**dk).identify(est)
    except CleverlyError as e:
        print(f"REFUSE {name}: at identify {type(e).__name__}: {str(e)[:160]}"); return
    pf=None
    try:
        pf=eff.planned_fits(**{k:v for k,v in kw.items() if k in ("method","cross_fit","n_folds","repeats","random_state")})
        pf_s="planned ok"
    except CleverlyError as e: pf_s=f"planned refuses {type(e).__name__}"
    except Exception as e: pf_s=f"planned CRASH {type(e).__name__}: {e}"[:150]
    FITS[0]=0
    try:
        r=eff.estimate(outcome_learner=ql or CLR(max_iter=1000),treatment_learner=CLR(max_iter=1000),random_state=1,**kw)
        f=r.to_frame(); print(f"FIT    {name}: fits={FITS[0]} [{pf_s}] "+"; ".join(f"{e}={p:.4g} {s}" for e,p,s in f[["estimand","psi","support"]].values))
    except CleverlyError as e:
        print(f"REFUSE {name}: fits_before={FITS[0]} [{pf_s}] {type(e).__name__}: {str(e)[:160]}")
    except Exception as e:
        print(f"CRASH  {name}: fits_before={FITS[0]} [{pf_s}] {type(e).__name__}: {str(e)[:200]}")
M=lambda **k: TMLEMethod(**k)
case("outcome_by_arm",ATE(reference=0),method=lambda: M(models=ModelSpec(outcome_by_arm=True)))
case("screen_treatment",ATE(reference=0),method=lambda: M(models=ModelSpec(screen_treatment=True)))
case("treatment_adjustment w0,w2,w4",ATE(reference=0),dk=dict(treatment_adjustment=("w0","w2","w4")))
case("stopping scaled_var",ATE(reference=0),method=lambda: M(targeting=Targeting(stopping="scaled_var")))
case("stopping sample_size one_step",ATE(reference=0),method=lambda: M(targeting=Targeting(stopping="sample_size",algorithm="one_step")))
case("step_bound 0.05",ATE(reference=0),method=lambda: M(targeting=Targeting(step_bound=0.05)))
case("iterate best",ATE(reference=0),method=lambda: M(targeting=Targeting(iterate="best")))
case("linear fluctuation binary",ATE(reference=0),method=lambda: M(targeting=Targeting(fluctuation="linear")))
case("step_bound with linear",ATE(reference=0),method=lambda: M(targeting=Targeting(fluctuation="linear",step_bound=0.1)))
case("conditional_form known_score w/o mechanism",ATT(reference=0),method=lambda: M(targeting=Targeting(conditional_form="known_score")))
case("fold targeting",ATE(reference=0),method=lambda: M(cross_fitting=CrossFitting(targeting_scheme="fold")))
case("cv_evaluation",ATE(reference=0),method=lambda: M(cross_fitting=CrossFitting(fold_evaluation=True)))
case("cv_evaluation rr",RiskRatio(reference=0),method=lambda: M(cross_fitting=CrossFitting(fold_evaluation=True)))
case("stratify_folds treatment",ATE(reference=0),method=lambda: M(cross_fitting=CrossFitting(stratify_by="treatment")))
case("n_folds=2",ATE(reference=0),n_folds=2)
case("n_folds=1",ATE(reference=0),n_folds=1)
case("n_folds=1500 (LOO)",ATE(reference=0),n_folds=1500)
case("repeats in sample",ATE(reference=0),cross_fit=False,repeats=2)
case("bootstrap 20",ATE(reference=0),method=lambda: M(inference=Inference(n_bootstrap=20)))
case("bootstrap 20 + scaled_var",ATE(reference=0),method=lambda: M(inference=Inference(n_bootstrap=20),targeting=Targeting(stopping="scaled_var")))
case("cluster jackknife without id",ATE(reference=0),method=lambda: M(inference=Inference(cluster_variance="jackknife")))
case("continuous no q_bounds cross-fit",ATE(reference=0),d=cd,ql=CLin())
case("continuous q_bounds narrow",ATE(reference=0),d=cd,ql=CLin(),q_bounds=(0,1))
case("continuous RR",RiskRatio(reference=0),d=cd,ql=CLin(),cross_fit=False)
case("rr with reference not a level",RiskRatio(reference=7))
case("ATE reference string on int arm",ATE(reference="0"))
case("alpha 0.1",ATE(reference=0),method=lambda: M(inference=Inference(alpha=0.1)))
case("alpha 1.5",ATE(reference=0),method=lambda: M(inference=Inference(alpha=1.5)))
case("g_bounds (0.6,0.4)",ATE(reference=0),g_bounds=(0.6,0.4))
case("g_bounds 0.6",ATE(reference=0),g_bounds=0.6)
case("g_bounds None",ATE(reference=0),g_bounds=None)
case("g_bounds -0.1",ATE(reference=0),g_bounds=-0.1)
case("max_iter 0",ATE(reference=0),method=lambda: M(targeting=Targeting(max_iter=0)))
case("tol 0",ATE(reference=0),method=lambda: M(targeting=Targeting(tol=0.0)))
case("submodel_alpha 0.5",ATE(reference=0),method=lambda: M(targeting=Targeting(submodel_alpha=0.5)))
