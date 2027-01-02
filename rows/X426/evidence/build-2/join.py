import warnings
from tests.unit.test_tilted_attributable import fit,missingness_tilt
from tests.unit.test_policy_ratio_interval import _mar_data,_mar_fit
for case,fn in [('two',fit),('empty',lambda:_mar_fit(_mar_data(),("ey0","ey1","ate","rr","or","ey_obs","par","paf")))]:
 with warnings.catch_warnings(record=True) as seen:
  warnings.simplefilter('always')
  f=fn()
  for k,e in f.estimates.items():
   print(case,k,e.psi,e._added,e.plugin_interval,e.inference,e.support.label)
  print(missingness_tilt(f,[-1.,0.,2.]).to_frame().to_string(index=False))
  print([w.category.__name__ for w in seen])
