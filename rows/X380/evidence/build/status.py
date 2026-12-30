"""One last-iterate draw, with its warning class, support and supplied records."""
from pathlib import Path
import warnings
import cleverly
from rank import CASES,law,D,M
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/"src")
name,sizes,j,fit=CASES[1]
d=law.DESIGNS_BY_NAME[name]
seed=D.draw_seed(name,sizes,j,51468,"property",M.SEED)
frame=law.draw(d,j,sizes,seed,latent="scaled")
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    result=M.subject(d,j,"ltmle_cross_fitted_"+fit).fit(frame,id=law.ID,**law.columns(d))
classes=sorted({w.category.__name__ for w in caught})
print(classes)
assert "QuasiBinomialSeparationWarning" in classes
for q in M.estimands(name):
    e=result.estimates[q.name]
    print(q.name,e.psi.hex(),e.plugin_std_error,e.supplies_inference,e.inference,e.support.label,len(e.deciding))
    if q.name=="msm_regimen[t]":
        assert e.supplies_inference and e.support.label=="experimental" and e.inference=="sparse_arm_plugin" and e.deciding
        assert abs(e.psi-.05329)<1e-5
