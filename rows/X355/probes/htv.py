"""canonical_hazard_time_varying, three levels: U per sample at the registered sizes, screen only (no fit)"""
import warnings; warnings.filterwarnings("ignore")
import proto2, collections; from cleverly.longitudinal import sequential as S
from tests.studies import canonical_hazard_time_varying as T
class Stop(BaseException): pass
proto2.MODE="iter"
def pf(*x): proto2.LOG.clear(); proto2.patched(*x); raise Stop
S.preflight_policy_support=pf
for n in (500,2000,4000):
    c=collections.Counter()
    for r in range(40):
        d,_=T.draw_scenario("three_arm",n,r)
        try: T.fit("three_arm",d); c["no stop"]+=1
        except Stop: c[max(u for _,u,_ in proto2.LOG)>0]+=1
        except Exception as e: c[type(e).__name__+str(e)[:90]]+=1
    print("three_arm",n,dict(c))
