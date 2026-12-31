"""Run in cleverly-tmle. Reuse rev 1's sufficient count checks only on equal designs."""
import re
from pathlib import Path
from tests.studies.evidence.registry import registered
from tests.studies import fold_targeted_cvtmle as ft
from rev2 import np, update, gate
import studies
import pyarrow.parquet as pq

records=registered()
hits=[]
for s in records:
    sources={Path(f) for f in s.modules if f.endswith('.py')}|{Path(mod.replace('.','/')+'.py') for mod in (s.runner_module,s.properties_module)}
    if any(f.is_file() and 'studies' in f.parts and re.search(r'cv_evaluation|fold_evaluation|targeting_scheme.{1,15}fold',f.read_text(encoding='utf8')) for f in sources):
        hits.append(s.slug)
        if (s.artifacts/'replicates.parquet').exists():print('available',s.slug)
print(len(records),len(hits))
previous=(Path(__file__).parent/'account.txt').read_text().splitlines()[-1].split(', ')
print('added',set(hits)-set(previous),'removed',set(previous)-set(hits))
# Skip outcome generation and repeated population quadrature.
from tests.studies.canonical_tmle import scenario_dgp
from tests.studies.evidence.seeds import replicate_seed
from functools import lru_cache
from cleverly.learners.crossfit import random_partition
laws={s:scenario_dgp(s) for s in ['binary','continuous']}
def allocation(mod,s,n,r):
    seed=replicate_seed(mod.STUDY,s,r)
    rng=np.random.default_rng(seed)
    law=laws[s]
    if s=='binary':
        w,_=law._latent(n,rng)
        g=np.clip(law.propensity(w),1e-9,1-1e-9)
    else:
        w=rng.normal(size=(n,law.n_latent))
        g=law.propensity(w)
    a=rng.binomial(1,g)
    if r in (0,1599):
        x,_=mod.draw_scenario(s,n,r)
        assert np.array_equal(a,x.A)
        if mod is ft:assert np.array_equal(ft.zepid_partition(n,seed)[0],x.fold)
    return a,seed

@lru_cache(None)
def arms(s,n,r):
    a,_=allocation(studies.cv,s,n,r)
    j=random_partition(n,10,seed=0)
    return tuple(min(int((a[t]==q).sum()) for _,t in j) for q in (0,1))
studies.arms=arms
k=[]
for r in range(ft.PRIMARY_REPLICATES):
    a,seed=allocation(ft,'binary',ft.PRIMARY_N,r)
    j=ft.zepid_partition(ft.PRIMARY_N,seed)[0]
    k.append([[(a[j==v]==arm).sum() for v in (0,1)] for arm in (0,1)])
k=np.array(k)
assert (k.sum(1)==500).all()
print('fold-targeted',len(k),k.min(),(~(update(k,500)&gate(k,fixed=True)).all(1)).sum())
for study in ('cvtmle_fold','learned_rule_cvtmle','learned_rule_cvtmle_boundary','few_cluster_fold_variance'):
    for pre in ('','property-'):
        path=Path('tests/canonical')/study/(pre+'replicates.parquet')
        if not path.exists():continue
        f=pq.ParquetFile(path)
        cols=(['property','cell'] if pre else ['scenario','estimand'])+['n','replicate']
        low=9999
        for batch in f.iter_batches(4096,columns=cols,use_threads=False):
            for a,b,n,r in zip(*(c.to_pylist() for c in batch.columns)):
                m,need=studies.screen(study,a if pre else 'primary',b if pre else a+':'+b,n,r)
                assert m>=need
                low=min(low,m)
        print(study,pre,f.metadata.num_rows,low,flush=True)
