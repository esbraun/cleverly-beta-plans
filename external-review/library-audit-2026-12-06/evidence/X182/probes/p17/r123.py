import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd, warnings, re
from dataclasses import replace
from cleverly.exceptions import RefusalReason
from cleverly.interventions import DoseQuantile, ModifiedPolicy, Shift, Incremental
from cleverly.longitudinal import LTMLE, DynamicRegimen, Separable, LongitudinalData
from cleverly.longitudinal.estimator import longitudinal_truncation_curve
from cleverly.assessment import assessment_capabilities
from tests.unit import test_hazard_refusals as R
from tests.unit import test_hazard_time_varying as TV
from tests.unit import test_hazard_time_varying_multinode as TM
from tests.unit import test_hazard_multinode as MN
from tests.discrete_law_point_survival import end_of_study_law, survival_law
from tests.discrete_law_hazard_time_varying import HeldLaw

OUT = []
def show(label, fn, cls, code):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); fn()
        print(f"[MISMATCH] {label}: NO EXCEPTION"); OUT.append((label,"NOEXC")); return
    except Exception as e:
        rf = getattr(e,'refusal',None)
        ok = (cls is None or type(e).__name__==cls) and (code is None or (rf is not None and str(rf.reason)==code))
        OUT.append((label, "TIED" if ok else "MISMATCH"))
        print(f"[{'TIED' if ok else 'MISMATCH'}] {label}: {type(e).__name__} reason={rf and rf.reason} | {str(e)[:150]!r}")

LAW = R.LAW
RF = R._refusing
# (d) isotonic
law = end_of_study_law()
show("123d H3 isotonic on end-of-study", lambda: LTMLE({"a1":1}, n_folds=1, isotonic=True, pseudo_learner=R._Refuse(), **RF()).fit(law.frame(), **law.fit_columns()), "CapabilityError","invalid_declaration")
show("123d H3 hazard on end-of-study", lambda: LTMLE({"a1":1}, n_folds=1, survival_model="hazard", **RF()).fit(law.frame(), **law.fit_columns()), "CapabilityError","invalid_declaration")
show("123d H5 isotonic + msm (iterated_mean)", lambda: LTMLE({"a1":1}, msm=R._msm(), isotonic=True, **RF()), "CapabilityError","api_redirection")
show("123d H5 isotonic + msm (hazard one_step)", lambda: LTMLE({"a1":1}, msm=R._msm(), isotonic=True, survival_model="hazard", targeting="one_step", **RF()), "CapabilityError","api_redirection")
# (c) hazard MTP beside ...
frame, columns = R._dose_frame()
show("123c H16 tuned cap", lambda: LTMLE({"up": Shift(0.5, cap=DoseQuantile(0.9), target="population")}, n_folds=1, survival_model="hazard", **RF()).fit(frame, **columns), "CapabilityError","api_redirection")
show("123c H19 msm", lambda: LTMLE({"a0":0,"up":R._up()}, n_folds=1, msm=R._msm(), survival_model="hazard", targeting="one_step", **RF()).fit(LAW.frame(), **LAW.fit_columns()), "CapabilityError","api_redirection")
law2 = survival_law(causes=2)
show("123c H20 Separable", lambda: LTMLE({"up": R._up(), "sep": Separable(arms={"death":0,"relapse":1}, first="death")}, n_folds=1, survival_model="hazard", targeting="one_step", **RF()).fit(law2.frame(), **law2.fit_columns()), "CapabilityError","api_redirection")
show("123c H24 pooled hazards", lambda: LTMLE({"a0":0,"up":R._up()}, n_folds=1, survival_model="hazard", hazard_pooling="pooled", **RF()).fit(LAW.frame(), **LAW.fit_columns()), "CapabilityError","api_redirection")
res = LTMLE({"a0":0,"up":R._up()}, n_folds=1, survival_model="hazard", targeting="one_step", outcome_learner=R.CellMeans(), treatment_learner=R.CellProbabilities(), censoring_learner=R.CellMeans()).fit(LAW.frame(), **LAW.fit_columns())
show("123c H25 hazard replay (policy)", lambda: res.diagnostics.truncation_curve(bounds=[0.05]), "CapabilityError","api_redirection")
# (b) several nodes
fc = LAW.fit_columns(held=False)
show("123b H22 non-categorical later node", lambda: R._multinode({"up": (0, Shift(0.5, cap=None), 0)}).fit(LAW.frame(), **fc, continuous_treatment=["A2"]), "CapabilityError","api_redirection")
law3 = survival_law(causes=2)
show("123b H18 Separable on several nodes", lambda: R._multinode({"a0": (0,0,0), "sep": Separable(arms={"death":0,"relapse":1}, first="death")}, targeting="one_step").fit(law3.frame(), **law3.fit_columns(held=False)), "CapabilityError","api_redirection")
show("123b(no cov) H15 MTP after first node", lambda: R._multinode({"up": (0, R._up(), 0)}).fit(LAW.frame(), **fc), "CapabilityError","api_redirection")
show("123b(no cov) H21 MTP at first of several nodes", lambda: R._multinode({"up": (R._up(), 0, 0)}).fit(LAW.frame(), **fc), "CapabilityError","api_redirection")
frame_p = LAW.frame()
for level in range(3): frame_p[f"p2_{level}"] = 1.0/3.0
known = {"A2": {level: f"p2_{level}" for level in range(3)}}
show("123b(no cov) H26 declared mechanism after node 1", lambda: R._multinode({"always": (1,1,1)}).fit(frame_p, **fc, treatment_probabilities=known), "CapabilityError","api_redirection")
data = LongitudinalData.from_frame(LAW.frame(), **fc)
show("123b(no cov) H23 markov_order", lambda: R._multinode({"a1": (1,1,1)}).fit(data.with_markov_order(1)), "CapabilityError","api_redirection")
n, T = 2000, 10
fr10, col10 = MN._random_panel(n, T)
coin = DynamicRegimen("coin", tuple(MN._coin(k) for k in range(1, T+1)))
show("123b(no cov) H17 too many enumerated paths", lambda: LTMLE({"coin": coin}, survival_model="hazard", n_folds=1, **MN._untouched()).fit(fr10, **col10), "CapabilityError","api_redirection")
# (b) with covariate after baseline: H27
mlaw = TM.LAW
for kind, node in (("mtp",1),("mtp",2),("tilt",1),("tilt",2)):
    fr = mlaw.frame()
    cols = TM._declared(mlaw, fr) if kind=="tilt" else mlaw.columns()
    reg = TM._mtp_regimen(node) if kind=="mtp" else TM._tilt_regimen(node)
    show(f"123b(cov) H27 {kind} node {node}", lambda reg=reg, fr=fr, cols=cols: LTMLE({"never":0, reg.label: reg}, survival_model="hazard", targeting="one_step", pseudo_learner=TV._refuse()["outcome_learner"], **TV._refuse()).fit(fr, **cols), "CapabilityError","api_redirection")
# (a) covariate after baseline (held design)
hl = HeldLaw()
show("123a H28 per-horizon algorithm", lambda: LTMLE(TV.STATIC, survival_model="hazard", **TV._refuse()).fit(hl.frame(), **hl.columns()), "MethodConfigurationError","api_redirection")
show("123a H29 msm", lambda: LTMLE(TV.STATIC, survival_model="hazard", targeting="one_step", msm=TV._msm(), **TV._refuse()).fit(hl.frame(), **hl.columns()), "CapabilityError","api_redirection")
for rule in ("scaled_var","sample_size"):
    show(f"123a H30 stopping={rule}", lambda rule=rule: LTMLE(TV.STATIC, survival_model="hazard", targeting="one_step", stopping=rule, **TV._refuse()).fit(hl.frame(), **hl.columns()), "MethodConfigurationError","api_redirection")
resv = TV.fit(hl, TV.STATIC)
show("123a H31 replay", lambda: resv.diagnostics.truncation_curve(bounds=[(1e-3,1.0),(1e-2,1.0)]), "CapabilityError","api_redirection")
print(); import collections; print(collections.Counter(v for _,v in OUT))
