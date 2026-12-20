"""One fixed data set per law. Inspect estimates, never regenerate a study."""
from pathlib import Path
import sys
import warnings

root=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(root),str(root/"src")]
import numpy as np
from tests.studies import _option_by_arm_law as arm, _option_adjustment_laws as adj
from tests.studies import point_survival_properties as surv
from tests.studies.support_cases import CASES, classification
from cleverly._support import support_for

np.random.seed(712)
def check(tag,expectation,fn):
    print(tag,"expect",expectation)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            fn()
        except Exception as ex:
            print("error",type(ex).__name__,str(ex))
        print("warnings", sorted({str(u.message) for u in w}))

def show(law,setting,target):
    st=law.SETTINGS[setting]
    sample=law.draw("LB" if law is arm else "LDA",2000,712)
    settings={"estimands":(target,), "n_jobs":1, "random_state":712}
    design=dict(outcome="Y",treatment="A",covariates=list(law.COVARIATES))
    if law is adj:
        design["treatment_covariates"]=list(law.SUBSET)
        model=law.estimator(st,2000,**settings)
    else:
        model=law.estimator(st,**settings)
    e=model.fit(sample,**design).single()[target]
    print(e.psi,e.ci,e.support)

for law,settings in ((arm,("binary_in_sample","binary_stacked")),
                     (adj,("lda_in_sample","lda_stacked"))):
    for setting in settings:
        for target in ("ate","rr","or","att"):
            check((setting,target),"supported" if target=="ate" else "scope warning, experimental or refusal",
                  lambda:show(law,setting,target))

def survival(label):
    r=surv.fit_label(label,surv.draw(label,2000,712))
    print(next(iter(r.estimates.values())).support)
for label in ("survival_t5","weighted_t5"):
    check(label,"numeric X13 fixed-weight failure only on weighted fit",lambda:survival(label))

# Synthetic classification only. Cases stop at the classifier. No model is fitted.
def point(c):
    group=classification(c)
    for status in ("influence_curve","constant_node_plugin"):
        print(status,support_for(group,status))
for c in CASES:
    if c.row in ("G46.tmle.categorical_k5_learned","G46.sdr.sdr_categorical_k5_learned"):
        check(c.row,"no positive measured with learned treatment, inspect both status paths",
              lambda:point(c))

