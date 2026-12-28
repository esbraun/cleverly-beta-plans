import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import mut, cleverly.study as st
from tests.unit.test_settings_ownership import *
o=["Y1","Y"]
bv=[[],["L2"]]
class Spy: pass
d=LongitudinalTreatment(**{**NODES,"baseline":(bl:=["W1","W2"]),"time_varying":bv})
s=CausalStudy(PANEL,design=d); print('design obj', s.design is d, type(d.baseline), type(d.outcome))
from cleverly.datasets import *
f=PANEL.assign(Y0=0.0)
out=["Y"]
try:
    d=LongitudinalTreatment(**{**NODES,"outcome":out}); print(type(d.outcome), d.outcome is out)
    s=CausalStudy(PANEL,design=d); print(s.design.outcome is out)
except Exception as e: print(type(e),str(e)[:200])
