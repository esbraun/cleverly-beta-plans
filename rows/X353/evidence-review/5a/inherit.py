from cleverly import _longitudinal_floors as L,_inference_status as I
from collections import Counter
import importlib
key=(1,2,'none','end')
fam='ltmle_cross_fitted'
def check():
 f=I.LONGITUDINAL_ESTIMAND_FLOORS
 return [f[fam,I.PanelDesign(*key),k] for k in ('arm_mean_always_never','msm_log','msm_logit')]
print('initial',check())
print('x385',Counter(k.split('_')[0] for (a,d,k),v in I.LONGITUDINAL_ESTIMAND_FLOORS.items() if v<40 and d.levels!='continuous' and k.startswith(('rule','stochastic','msm'))))
L.ENTRY_RAISES+=((fam,key,'arm_mean_always_never',30),)
importlib.reload(I)
print('entry only',check())
L.FLOORS=tuple((a,d,tuple(max(t or 0,30) if (a,d,k)==(fam,key,'arm_mean_always_never') else t for k,t in zip(I._longitudinal_kinds(d),ts))) for a,d,ts in L.FLOORS)
importlib.reload(I)
print('after resolving before inheritance',check())
print('example X353 ships 30, X385 routed 12 ->',max(30,12),'X353 precautionary 40, X385 routed 12 ->',max(40,12))
