# mechanical checks of gates/pilot_review with synthetic reports, plus stop-None path
import numpy as np
from tests.studies import msm_cumulative_bound as st, _msm_cumulative_bound_law as law
from scipy.stats import binom,betabinom
# 1. support denominator empty
print("ordinary([]) stop:",st.ordinary([])["support"]["stop"], bool(st.ordinary([])["support"]["stop"]))
# 2. pilot_review on phase-0 / phase-2 reports: does it notice phase?
import inspect; src=inspect.getsource(st.pilot_review)+inspect.getsource(st.report); print("phase tested against 1/2 in report/pilot_review:", "phase ==" in src or "!= 1" in src.replace("}) != 1",""))
# 3. report of a phase-0 stream labelled rows -> accepted?
def row(i,phase): 
    s=dict(shown=True,caught=False,low=False,high_reach=False,added=False,hit=True,miss=False,reference=True,retained=True,ref_public=True,ref_hit=True,psi=0.,se=1.,truth=0.)
    return dict(id=i,key="S1",phase=phase,selection=s,bounded=dict(target="t"),reference=dict(values=dict(t=dict(psi=0.,se=1.))))
for ph in (0,3): print("phase",ph,"report passes all gates:",all(g["passed"] for g in st.report("S1",[row(i,ph) for i in range(16000)])["gates"].values()))
print("phase 1 rows, 16001.. extra accepted:",st.report("S1",[row(i,1) for i in range(17000)])["gates"]["available"])
