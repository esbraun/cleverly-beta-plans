"""Refit one fit set: family label start stop step mode. Mode old repeats the committed seeds, pilot the pilot seeds, fresh the root 33419791."""
import sys,time,json,numpy as np,warnings; warnings.filterwarnings('ignore')
from tests.studies.x334_fits import cells,h,fit_one
from tests.studies import hazard_time_varying_multinode_properties as hp
fam,lab,a,b,step,mode=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
spec=next(x for x in cells(h.STUDY.slug) if x.family==fam and x.label==lab)
f=open(f'rep_{fam}_{lab}_{mode}_{a}.jsonl','w')
for i in range(a,b,step):
    seed=hp._seed(fam,lab,i) if mode=='old' else int(np.random.SeedSequence([33419291 if mode=='pilot' else 33419791,*spec.key.encode(),i]).generate_state(1)[0])
    t=time.process_time()
    rows,shown,det=fit_one((spec,i),seed)
    for r in rows: f.write(json.dumps({k:(v.item() if hasattr(v,'item') else v) for k,v in dict(i=i,cell=r['cell'],est=r['estimate'],se=r['std_error'],cov=r['covered'],truth=r['truth'],lo=None).items()})+'\n')
    f.flush()
    if i==a: print(time.process_time()-t,flush=True)
