"""Run from tmle. Screen recorded rows without fitting. Regenerate design only."""
from pathlib import Path
import re,time,json,collections
import numpy as np
import pyarrow.parquet as pq
from tests.studies import fold_evaluated_strata as ss,fold_evaluated_strata_properties as sp
from tests.studies import fold_evaluated_cvtmle as cv
from tests.studies.evidence.seeds import replicate_seed,stream_seed
from cleverly.learners.crossfit import random_partition
from screen import permits,F
from functools import lru_cache
root=Path(__file__).resolve().parent
suffix=sp.suffixes(ss.STUDY)
@lru_cache(None)
def floor(v,r):
    return next(i for i in range(2,500) if permits(i,v,r))
@lru_cache(None)
def cells(family,setting,n,rep):
    if family=='primary':
        a=replicate_seed(ss.STUDY,setting,rep)
        b=stream_seed(ss.STUDY,'fold_partition','primary',setting,rep)
    else:
        suffixes=suffix[family,setting]
        a=stream_seed(ss.STUDY,'property_sample',family,setting,rep,*suffixes)
        b=stream_seed(ss.STUDY,'fold_partition',family,setting,rep,*suffixes)
    rng=np.random.default_rng(a)
    s=ss.law.stratum_of(rng.uniform(-1,1,n))
    w=ss.law.weight(rng.binomial(1,.5,n))
    j=random_partition(n,5,seed=b)
    sizes=np.array([np.bincount(s[t],minlength=3) for _,t in j]).min(0)
    if rep==0:
        frame=ss.law.draw(setting,n,a)
        assert np.array_equal(frame.S,s) and np.array_equal(frame.w,w)
    need=floor(5,F(5,2) if ss.law.LAWS[setting].weighted and np.ptp(w) else 1)
    return tuple(int(i) for i in sizes)+(int(min(sizes)),need)
@lru_cache(None)
def arms(setting,n,rep):
    frame,_=cv.draw_scenario(setting,n,rep)
    a=frame.A.to_numpy()
    return tuple(min(int((a[j]==k).sum()) for _,j in random_partition(n,10,seed=0)) for k in (0,1))
def screen(study,family,cell,n,rep):
    if study=='fold_evaluated_strata':
        if family=='primary':
            setting,name=cell.split(':')
            match=re.search(r'S=(\d)',name)
            idx=int(match[1]) if match else 3
        else:
            setting=next(k for k in ss.law.LAWS if cell.startswith(k+'_'))
            z=cell.split('__')[0].split('_')[-1]
            idx=3 if z=='all' else int(z[-1])
        counts=cells(family,setting,n,rep)
        return counts[idx],counts[-1]
    if study=='cvtmle_fold' and family=='primary':
        setting,name=cell.split(':')
        if name in ('att','atc'):return arms(setting,n,rep)[int(name=='att')],8
    if study=='few_cluster_fold_variance':
        v,j=map(int,re.search('_v(\\d+)_j(\\d+)',cell).groups())
        return j//v,2
    if cell=='in_sample_control':return n,0
    return n//10,8

def run(study):
    stats=collections.defaultdict(lambda:[0,0,10**9,0,0,0,0.,0.,0.,0.])
    start=time.process_time()
    for prefix in ('','property-'):
        path=Path('tests/canonical')/study/(prefix+'replicates.parquet')
        cols=(['property','cell','role'] if prefix else ['scenario','estimand'])+['n','replicate','covered','estimate','truth','std_error']
        for batch in pq.ParquetFile(path).iter_batches(batch_size=4096,columns=cols,use_threads=False):
            for row in zip(*(c.to_pylist() for c in batch.columns)):
                if prefix:family,cell,role,n,rep,cov,e,truth,se=row
                else:
                    setting,name,n,rep,cov,e,truth,se=row
                    family,cell,role='primary',setting+':'+name,'primary'
                actual,need=screen(study,family,cell,n,rep)
                z=stats[family,cell,role]
                z[0]+=1
                z[1]+=int(actual<need)
                z[2]=min(actual,z[2])
                z[3]=need
                if actual>=need and cov is not None and e is not None and se is not None:
                    z[4]+=1
                    z[5]+=int(cov)
                    z[6]+=e-truth
                    z[7]+=(e-truth)**2
                    z[8]+=se
                    z[9]+=se**2
    out=['family,cell,role,rows,flagged,minimum,need,kept_measured,covered,error,sq_error,se,sq_se']
    for key,z in sorted(stats.items()):out.append(','.join(map(str,(*key,*z))))
    (root/(study+'.csv')).write_text('\n'.join(out)+'\n',newline='\n')
    print(study,len(stats),sum(z[0] for z in stats.values()),sum(z[1] for z in stats.values()),time.process_time()-start,flush=True)
if __name__=='__main__':
    for line in (root/'inventory.txt').read_text().splitlines():
        slug,study,_,_,_,tables,*_=json.loads(line)
        if tables and not (root/(study+'.csv')).exists():run(study)
