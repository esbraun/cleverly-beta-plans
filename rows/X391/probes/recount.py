"""Run in cleverly-tmle. Stream both strata studies by recorded key."""
import re
import numpy as np
import pyarrow.parquet as pq
from collections import Counter
from functools import lru_cache
from tests.studies import (fold_evaluated_strata as e, learned_rule_strata as l,
    fold_evaluated_strata_properties as ep, learned_rule_strata_properties as lp)
from tests.studies.evidence.seeds import replicate_seed, stream_seed
from cleverly.learners.crossfit import random_partition

for mod,prop in [(e,ep),(l,lp)]:
    rec=mod.STUDY
    suffix=prop.suffixes(rec)
    print(rec.slug, list(suffix),flush=True)
    stats=Counter()
    minimum={}
    @lru_cache(None)
    def design(f,s,n,r):
        if f=='primary':
            a=replicate_seed(rec,s,r)
            b=stream_seed(rec,'fold_partition',f,s,r)
        else:
            args=f,s,r,*suffix[f,s]
            a=stream_seed(rec,'property_sample',*args)
            b=stream_seed(rec,'fold_partition',*args)
        rng=np.random.default_rng(a)
        x=e.law.stratum_of(rng.uniform(-1,1,n))
        w=e.law.weight(rng.binomial(1,.5,n))
        if r==0:
            frame=mod.law.draw(s,n,a)
            assert np.array_equal(frame.S,x) and np.array_equal(frame.w,w)
        if 'weighted' not in s.replace('unweighted',''):w=np.ones(n)
        m=np.array([np.bincount(x[j],minlength=3) for _,j in random_partition(n,5,seed=b)])
        m=np.column_stack((m,m.sum(1)))
        assert m.min()>0
        z=1/m
        A=z.sum(0)
        moments=[]
        for i in range(4):
            u=w[x==i] if i<3 else w
            q=u/u.mean()
            moments.append((q.max(),(q*q).mean()-1,u.max()/u.min()))
        h,c,R=np.array(moments).T
        gap=1-(2*h-1-c)*(z*z).sum(0)/A-.8649*(1+c*A)
        lo=m.min(0)
        old=lo*(lo-1)/(R+lo-1)**2<.8649*(1+5*(R-1)**2/(4*R*lo))
        bad=(lo<2)|(gap < -1e-12)
        key=f,s
        minimum[key]=min(minimum.get(key,(99,)),(float(gap.min()),r,int(lo.min())))
        stats[key]+=np.array([1,old[0],old.any(),bad[0],bad.any()],int)
        bad[3]=bad.any()
        return tuple(bad)
    for pre in ('','property-'):
        file=pq.ParquetFile(rec.artifacts/(pre+'replicates.parquet'))
        cols=(['property','cell','role'] if pre else ['scenario','estimand'])+['n','replicate']
        rows=Counter()
        for batch in file.iter_batches(4096,columns=cols,use_threads=False):
            for row in zip(*(x.to_pylist() for x in batch.columns)):
                if pre:
                    f,cell,role,n,r=row
                    s=next(s for family,s in sorted(suffix,key=lambda t:-len(t[1])) if f==family and cell.startswith(s+'_'))
                    label=cell.split('__')[0].split('_')[-1]
                    i=3 if label=='all' else int(label[-1])
                else:
                    s,name,n,r=row
                    f=role='primary'
                    hit=re.search('S=([0-2])',name)
                    i=int(hit[1]) if hit else 3
                rows[role,bool(design(f,s,n,r)[i])]+=1
        print(file.metadata.num_rows,rows,flush=True)
    for k,v in stats.items():print(k,'draws old0 oldMarg new0 newMarg',v,'min gap,rep,min count',minimum[k],flush=True)
