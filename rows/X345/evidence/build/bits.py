"""Use identical witnesses on both checkouts, saving binary64 values in hex."""
from pathlib import Path
import runpy, warnings,json,traceback
import numpy as np
import cleverly
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.msm import MSM
from tests.unit.test_plotting_result_matrix import _boundary_node
from tests.unit._capability_sweep_support import _duration_design
from cleverly.estimators import AdaptiveIPTW
from sklearn.linear_model import LogisticRegression,LinearRegression
warnings.filterwarnings('ignore')
tree=Path.cwd()
print(tree.name,Path(cleverly.__file__).relative_to(tree))
t=runpy.run_path(str(tree.parent/'tmle/tests/unit/test_constant_arm_any_outcome.py'))
d=t['frame'](5.)
d['S']=d.W
d['score']=.3*d.W+d.V
vary=d.copy()
vary['Y']=np.where(vary.A==0,2+vary.W.abs(),vary.Y)
out={}
def collect(name,fit):
    try:
        result=fit()
        if name.startswith("curve"):
            table=result.to_frame()
            out[name]={str(i):[float(r.estimate).hex(),float(r.std_error).hex(),float(r.lower).hex(),float(r.upper).hex(),r.status] for i,r in table.iterrows()}
        else:
            out[name]={k:[float(e.psi).hex(),*([float(e.std_error).hex(),*[float(x).hex() for x in e.ci]] if e.supplies_inference else []),e.inference,e.support.label,e.support.row] for k,e in result.estimates.items()}
        print(name,len(out[name]),flush=True)
    except Exception:traceback.print_exc()
for suffix,x in [("var",vary),("fixed",d)]:
    collect('cost_'+suffix,lambda:t['point'](x))
    b=x.assign(Y=(x.Y>5).astype(int)) if suffix=="fixed" else t["frame"](0.,True).assign(Y=np.random.default_rng(4).binomial(1,.4,len(x)))
    collect('binary_'+suffix,lambda:t['point'](b,binary=True))
    collect('cde_'+suffix,lambda:t['TMLE'](estimands=("ate","att"),**t["settings"]()).fit(x,outcome='Y',treatment='A',covariates=['W','V'],intermediate='M')[1.])
    collect('iptw_'+suffix,lambda:AdaptiveIPTW(treatment_learner=LogisticRegression(),reduced_outcome_learner=LinearRegression(),cross_fit=False,random_state=0,simultaneous=False,estimands=["ey1","ey0","ate"]).fit(x,outcome="Y",treatment="A",covariates=["W","V"],treatment_probabilities=np.full((len(x),2),.5)).single())
    for route in ('mediation','score','curve','panel'):
        collect(route+'_'+suffix,lambda:t[route](x))
    collect('trial_'+suffix,lambda:t['trial'](x.assign(S=x.V)))
    def long(regimens,**options):
        return LTMLE(regimens,n_folds=2,**t['settings'](),**options).fit(x,outcome="Y",treatment=["A"],baseline=["W","V"])
    collect('msm_'+suffix,lambda:long({"always":1,"never":0},msm=MSM(design=_duration_design,terms=("(intercept)","duration"),design_kind="known")))
    collect('stochastic_'+suffix,lambda:long([DynamicRegimen("mix",(Stochastic(lambda h:np.full((len(h),2),.5),"half",density_kind="known"),))]))
    collect('dynamic_'+suffix,lambda:long([DynamicRegimen("rule",(lambda h:np.asarray(h["V"]),),rule_kind="known")]))
collect('hazard_var',_boundary_node)
three=t['frame'](0.,True)
three.loc[three.A==0,'A']=2
three.loc[(three.A==1)&(three.V==0),'A']=0
three['V']=np.arange(len(three))%2
collect("three_fixed",lambda:t["point"](three,("att","atc"),True))
path=Path(__file__).with_name("bits-"+tree.name+".json")
path.write_text(json.dumps(out,indent=1),newline="\n")
print(len(out))