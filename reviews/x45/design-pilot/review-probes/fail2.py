import warnings
warnings.simplefilter("ignore")
from tests.studies import parametric_gformula_properties as p
from tests.studies import canonical_parametric_gformula as s
from tests.studies.evidence.seeds import stream_seed
from cleverly.longitudinal import LTMLE
from cleverly.learners import GLM
frame = p.draw("G1", 2000, stream_seed(p.STUDY, "design_pilot", "shared_g1", 44))
cols = s._columns("G1")
for keys in (("treat_all","treat_none"), ("rule",), ("treat_all",), ("treat_none",)):
    regs = {k: s.regimens("G1")[k] for k in keys}
    try:
        LTMLE(regs, reference=None, outcome_learner=GLM(), treatment_learner=GLM(), censoring_learner=GLM(), simultaneous=False, random_state=0).fit(frame, **cols)
        print(keys, "ok")
    except Exception as e:
        print(keys, "FAIL", str(e)[:60])
import numpy as np
f=frame
fol = (f.A1==1)&(f.C1==1)&(f.A2==1)&(f.C2==1)&(f.A3==1)&(f.C3==1)
print("treat_all followers", fol.sum(), f.loc[fol, ["L1","L2","L3","Y"]].mean().round(3).to_dict())
fol0 = (f.A1==0)&(f.C1==1)&(f.A2==0)&(f.C2==1)&(f.A3==0)&(f.C3==1)
print("treat_none followers", fol0.sum(), f.loc[fol0].groupby(["L1","L2","L3"]).Y.agg(["size","mean"]))
