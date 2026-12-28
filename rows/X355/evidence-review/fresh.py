"""Fresh samples of the registered cell sdr_policy_k5 (n = 44,000), fitted where a treatment path is empty.
Seeds 355,000,000 + i, none of them registered. python fresh.py PART OF FROM TO OUT.csv"""
import sys,time,dataclasses,warnings; warnings.filterwarnings("ignore")
import numpy as np
from tests.studies import canonical_long_horizon_sdr as S
from tests.studies.long_horizon_primary import fit,truths,contrast_name
from tests.studies import long_horizon_common as common
from tests.discrete_law_longitudinal_horizon import draw
p,of,a,b,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),open(sys.argv[5],"a")
sc=next(s for s in S.SCENARIOS if s.name=="sdr_policy_k5"); truth=truths(sc)["ate_regimen[taper vs mix]"]
for i in range(a+p,b,of):
    f=draw(5,3,44000,355_000_000+i,sc.law); ok=np.ones(len(f),bool); h=np.zeros(len(f),int); miss=0
    for t in range(1,6):
        ok&=f[f"C{t}"].to_numpy()==1; h=h*3+np.nan_to_num(f[f"A{t}"].to_numpy()).astype(int); miss+=3**t-len(np.unique(h[ok]))
    if not miss: continue
    t0=time.time(); r=common.fit(f,sc.K,sc.m,sc.plans,estimator="SDR",n_folds=sc.n_folds,g_bounds=common.G_BOUNDS); e=r.contrast(lambda q:q[0]-q[1],["ey_regimen[taper]","ey_regimen[mix]"])
    old=sum(r[f"ey_regimen[{k}]"].unseen.shift if r[f"ey_regimen[{k}]"].unseen else 0. for k in ("taper","mix")); se=e.plugin_std_error
    print(i,miss,e.psi,se,old/se,(e.unseen.shift if e.unseen else 0.)/se,truth,int(abs(e.psi-truth)<=1.959964*se),e.inference,round(time.time()-t0,1),sep=",",file=out,flush=True)
