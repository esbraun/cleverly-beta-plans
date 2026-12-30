from rates import run,settled,scores,Path
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.cluster_jackknife import refit_withheld
import numpy as np
path=Path(__file__).with_suffix('.csv')
if not path.exists(): path.write_bytes(b'seed,full,children,bad,sep,interval1,interval0,allfail,rel,loss\n')
for seed in range(39300+len(path.read_text().splitlines())-1,39330):
    x,c,w=run('L',seed,18,p=.04,regimens={'one':[1],'zero':[0]})
    bad=[a for a in c if not settled(a)]
    fs=[f for a in bad for f in scores(a) if not f.converged]
    shown=[e for e in x.estimates.values() if e.supplies_inference]
    if shown and bad:
        a=loads(dumps(x))
        print(seed,[(k,e.psi,e.inference,e.support.label,e.ci if e.supplies_inference else None)
                    for k,e in a.estimates.items()],
              [(i,[(k,fit.converged,refit_withheld(v.estimates[f'ey_regimen[{fit.regimen.label}]'])) for k,fit in v.repeats[0].fits.items()])
               for i,v in enumerate(c) if not settled(v)],flush=True)
    with path.open('a',newline='') as out:
        print(seed,int(settled(x)),len(c),len(bad),sum(f.separation is not None for f in fs),
              int(x['ey_regimen[one]'].supplies_inference),int(x['ey_regimen[zero]'].supplies_inference),
              sum(all(refit_withheld(e) for e in a.estimates.values()) for a in bad),
              max([f.relative_score_norm for f in fs] or [0]),len(shown) if bad else 0,sep=',',file=out)
