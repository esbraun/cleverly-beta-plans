from repro import fit
from cleverly.sensitivity.missingness import _tilt_targets,_targeted_tilt
from dataclasses import replace
f=fit(cross_fit=True,n_folds=3,repeats=3)
e=_targeted_tilt(f,list(_tilt_targets(f).values()),2.,{0.:1.,1.:1.})["paf"]
k=e.leverage.multiplier
old=replace(e,variance=e._split_base+k*(e.variance-e._split_base))
for name,x in [("BASE leverage",e),("earlier leverage",old)]:
    print(name,k,x.psi,x.std_error,*x.ci)
