"""Clustered score copies. Each cluster has the same eight rows."""
import numpy as np,pandas as pd,warnings
from tests.unit.test_score_silent_cells import assess
from cleverly import effect_curves as ec
warnings.simplefilter('ignore')
d=pd.DataFrame(dict(S=np.tile(np.repeat([0.,1.],4),80), W=np.tile([-1.,1.],320), A=np.tile([0.,0.,1.,1.],160), psu=np.repeat(np.arange(80),8)))
d['Y']=np.tile([1.,0.,0.,1.,0.,1.,1.,0.],80)
d['Z']=-d.S
for scale in ['difference','log_ratio']:
 try:
  a=assess(d,scale,cluster='psu')
  e=a['risk_difference[S - Z]']
  print(scale,a.status,a.span,e.psi,e.plugin_std_error,e.inference)
 except ZeroDivisionError as ex:
  trace=ex.__traceback__
  while trace.tb_next: trace=trace.tb_next
  v=trace.tb_frame.f_locals
  print(scale,type(ex).__name__,trace.tb_frame.f_code.co_name,
        'H norm',v['size'](v['at_t'],v['at_r']),'pair SE',v['own'],
        'lost numerator',abs(v['mean'])+2*v['error'](v['centred']))
