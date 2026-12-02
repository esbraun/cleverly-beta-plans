import os
import sys, time
sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle"))
import numpy as np
from tests.studies import _learner_assessment_laws as L
for law in ("L1","L2"):
    f = L.draw_law(law, 1000, 1, slope=0.5)
    for p in ("P-ok","P-mis"):
        t=time.time(); r=L.fit(law,p,f,1); dt=time.time()-t
        e=r["ate"]; print(law,p,round(dt,2),float(e.psi),float(e.std_error))
print(L.truth("L2", slope=0.5))
