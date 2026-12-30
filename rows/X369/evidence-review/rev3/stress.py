import sys
from pathlib import Path
base=Path('scratch/rare.py').read_text().split('for J,p in')[0]
exec(base.replace("LTMLE({'always':1}","LTMLE(reg").replace("rare-","stress-").replace("bad.append(float(max(abs(s.score/s.score_scale))))","bad.extend(float(max(abs(z.score/z.score_scale))) for z in (s.folds or [s]) if not z.converged)").replace("dict(max_iter=it)","dict(max_iter=it,**extra)"))
from cleverly.interventions import FittedPolicy,ModifiedPolicy
from cleverly.longitudinal import DynamicRegimen
def step(f):
 k=1 if kind=='constant' else int(f.Y[f.A==1].mean()>f.Y[f.A==0].mean())
 return ModifiedPolicy(str(k),apply=lambda a,h:np.full(len(a),float(k)),policy_kind='known')
for kind,J,p,it,count in [('best',20,.5,5,1),('static',10,.15,4,50),('constant',10,.08,0,100),('constant',16,.05,0,60)]:
 reg={'always':1} if kind=='static' else [DynamicRegimen('q',(FittedPolicy('p',fit=step,target='fold_average'),))]
 extra=dict(step_bound=.1) if kind=='best' else {}
 for seed in range(375,375+count):
    if 'patch' in sys.argv and kind!='best' and str(seed) not in sys.argv:continue
    rng=np.random.default_rng(seed);n=8*J
    d=pd.DataFrame(dict(id=np.repeat(np.arange(J),8),W=rng.normal(size=n),A=rng.integers(2,size=n),Y=rng.integers(2,size=n) if kind=='best' else rng.binomial(1,p,n)))
    try:a=run(it)
    except Exception as err:print(kind,J,seed,'error',str(err)[:65]);continue
    print(kind,J,seed,*a,run(60) if a[0] and a[1]==1 else '',flush=True)
