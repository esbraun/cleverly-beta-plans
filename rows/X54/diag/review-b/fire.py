import numpy as np, pandas as pd, sys
from scipy import stats
sys.path.insert(0,'/home/user/x54-b')
from tests.studies import boundary_node_ltmle as study
from tests.studies import boundary_node_properties as props
from tests.studies.evidence.inference import clopper_pearson
d=pd.read_csv('/home/user/x54-b/tests/canonical/boundary_node_ltmle/pilot.csv.gz',keep_default_na=False)
loss={c.name:(d[(d.cell==c.name)&(d.lost!='')].shape[0]/3)/400 for c in study.CELLS}
R=4000
rng=np.random.default_rng(2)
rows=[]
for c in study.CELLS:
  for tg in study.TARGETS:
    name=study.cell_name(c.name,tg,'supplemented')
    g=d[(d.cell==c.name)&(d.target==tg)&(d.lost=='')]
    f=g.firing.astype(str).isin(['True','1'])
    cov=pd.to_numeric(g.supplemented_covered)[f]
    ef=study.expected_firing(c,tg)
    p=loss[c.name]; cf=cov.mean() if len(cov) else np.nan
    gated=name in props.FIRING_CELLS
    # pass prob with worst-case fills: k lost all firing misses
    ok=0;S=2000
    for s in range(S):
        k=rng.binomial(R,p)
        n=rng.binomial(R-k,ef/R)
        h=rng.binomial(n,cf)
        ok+= clopper_pearson(h,n+k,confidence_level=0.99).low>=0.90
    allcov=pd.to_numeric(g.supplemented_covered).mean()
    rows.append((c.name,tg,gated,round(ef),f.sum(),round(cf,4),round(allcov,4),ok/S))
print(pd.DataFrame(rows,columns=['cell','tg','gated','exp_fire_4000','pilot_fire','fire_cov','all_cov','pass_wc']).to_string())
# predictive trip of failure bound for crossfit: p ~ Beta(7,395)
ps=rng.beta(7,395,200000); k=rng.binomial(4000,ps)
print('P(k>200) crossfit predictive', (k>200).mean(), 'P(k>65)',(k>65).mean(), 'q95',np.quantile(k,0.95))
ps=rng.beta(3,399,200000); k=rng.binomial(4000,ps); print('n100 P(k>200)',(k>200).mean())
