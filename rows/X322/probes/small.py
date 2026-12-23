import sys, warnings; sys.path.insert(0,"/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
from dataclasses import replace
import numpy as np
from cleverly.validation._interpretation import *
from cleverly.validation import _interpretation as I
from tests.unit import test_longitudinal_verdict_scope as V
from cleverly.longitudinal import *
import cleverly.longitudinal as L
from tests.studies import canonical_point_survival_hazard as H, evalue_limit_coverage as E
r=V.time_to_event(); C=L.SurvivalDRTMLE
f,_=E.draw_from_seed("E4",2000,5); d=H.SCENARIOS[E.SURVIVAL_SCENARIO].container(f)
for m in (None,100):
    kw=dict(n_folds=1,simultaneous=False,random_state=0,guard=(),**H.primary_learners(),**({} if m is None else {"max_iter":m}))
    try: q=C(H.REGIMENS,reference=H.REFERENCE,**kw).fit(d)
    except Exception as x: print(type(x).__name__,str(x)[:300]); continue
    c=I.fit_configuration(q,E.NUMERATOR); print("max_iter",m,c.method,I.path_method(q),c.procedure, q[E.NUMERATOR].psi-r[E.NUMERATOR].psi, q[E.NUMERATOR].std_error-r[E.NUMERATOR].std_error)
    try: v=V.evalue(q,5); print(v.limit_descriptive, v.limit_reading and v.limit_reading.sentence[-160:])
    except Exception as x: print(type(x).__name__,str(x)[:300])
s=V.measured("SN1"); b=next(n for n in s.estimates if n.startswith("blip["))
c=replace(I.fit_configuration(s,b),replicates=20,placebo_draw="markov"); print(I.resolve("placebo","t",c).plain[-260:])
# constant weights on the tilt
import tests.studies.missingness_tilt_inference as M
print([n for n in dir(M) if "fit" in n.lower() or "draw" in n.lower()])
