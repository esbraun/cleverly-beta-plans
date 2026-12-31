"""Questions about the specification. No study draw."""
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
from tests.unit.test_missingness_tilt_targeted import _fit, _tilt_targets, targeted_tilt_estimates
from cleverly.sensitivity.missingness import _targeted_tilt, missingness_tilt
from tests.studies.missingness_tilt_inference import tilt_rows
names=('ey0','ey_obs','par','paf')
f=_fit(cross_fit=True,repeats=3,estimands=names)
targets=list(_tilt_targets(f).values())
direction=dict.fromkeys(f.data.arm_codes,1.)
parts=[targeted_tilt_estimates(f,r,targets,1.,direction)[0]['par'] for r in f.repeats]
print('split checks',[(p._withheld_tilt,p.variance,p._added,p._contrast.exact) for p in parts])
m=_targeted_tilt(f,targets,1.,direction)['par']
print('median',m._withheld_tilt,m._contrast,m.variance_source)
table=missingness_tilt(_fit(estimands=names),[1.],estimands=['par']).to_frame()
print(table.to_string(index=False))
try:
    tilt_rows(table,{},scenario="natural_course",replicate=0,n=600,initial={})
except AssertionError as e:
    print(type(e).__name__,e)


from tests.unit.test_attributable_mar_stack import _fit as stacked
for fit in [_fit(estimands=names), stacked(names,cross_fit=False),stacked(names,cross_fit=True)]:
    ratio=fit.ratio('ey0','ey_obs')
    for e in (ratio,fit['paf']):
        print('scale',e.name,e.psi,e.std_error,e.ci,e.pvalue,e._added)

