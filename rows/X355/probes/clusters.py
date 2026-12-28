"""rule on few_cluster_longitudinal_designs, a registered study that the plan's table omits. No fits: stops after the preflight."""
import sys
import warnings; warnings.filterwarnings("ignore")
import proto2 as proto, numpy as np
from cleverly.longitudinal import sequential as S
from tests.studies import few_cluster_longitudinal_designs as D, clustered_panel_laws as law
class Stop(BaseException): pass
p=S.preflight_policy_support
def stop(d,pl,h,f): p(d,pl,h,f); raise Stop
S.preflight_policy_support=stop; proto.MODE="iter"
for name in D.S_L2.designs:
    de=law.DESIGNS_BY_NAME[name]
    if de.continuous or not name.startswith("k3_l3") or name.split("_",2)[2] not in sys.argv[1]: continue
    for J in (10,14,16,20,30,39):
        ref=0;shipped=0;mx=[];N=100
        for r in range(N):
            seed=D.draw_seed(name,"unequal40",J,r,"property")
            f=law.draw(de,J,"unequal40",seed); f=f[0] if isinstance(f,tuple) else f
            proto.LOG.clear(); k=law.columns(de); o=k.pop("outcome")
            try: D.subject(de,J,"ltmle_in_sample","known").fit(f,outcome=o,id=law.ID,**k)
            except Stop: pass
            except Exception as e: shipped+=1; msg=str(e)[:90]; continue
            v=max([x[1]*np.sqrt(x[2]) for x in proto.LOG],default=0); mx.append(v); ref+=v>=.5
        print(name,"J",J,"shipped refusals",shipped,"new refusals",ref,"of",N,"max demand",round(max(mx,default=0),1),flush=True)
