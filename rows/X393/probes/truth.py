"""Every treated cell is half successes. Exact arm score root gives +/-4/(15*m) for the point ATE in every deletion."""
import numpy as np
from oracle import run,settled,scores,one,reason,se
for m in (8,24,40):
    for opts in [{},dict(max_iter=1,step_bound=1e-5)]:
        x,c,w=run('R',370,16,m,law='flat',**opts)
        e=one(x)
        print(m,opts,'full',settled(x),e.psi,e.inference,e.support.label,
              'bad',sum(not settled(a) for a in c),'failed checks',sum(bool(reason(a)) for a in c),
              'relative',max(f.relative_score_norm for a in c for f in scores(a)),
              'max error',max(abs(one(a).psi-(2*(i%2)-1)*4/(15*m)) for i,a in enumerate(c)),
              'truth',np.sqrt(15)*4/(15*m),'JK1',se('R',x,c),e.ci if e.supplies_inference else None,
              [v.category.__name__ for v in w])
