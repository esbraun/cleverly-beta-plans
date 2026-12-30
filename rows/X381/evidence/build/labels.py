"""The two sweep cases in which the paired row retains its interval but changes support."""
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[2]/'probes/fourth'))
from sweep import frame,pattern,designs,hold,np
for seed in (22,165):
 d=frame(pattern(240,0.,1.),seed=seed)
 run=hold(d.assign(S=.15+.25*d.W.to_numpy()),"log_ratio",cross_fit=True,n_folds=3)
 for name,s,z in designs(d,np.random.default_rng(1000+seed)):
  if name=="binary+noise 1e-8":
   r=run(s,z)
   e=r.rows()[-1][-1]
   print(seed,r.span['rank'],e.support.label,e.inference,e.deciding[0].row_count,e.psi,e.std_error,e.support.reason[:300])
