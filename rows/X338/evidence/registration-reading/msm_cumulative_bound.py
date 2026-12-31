"""Run from workspace root with source and repository first on PYTHONPATH."""
from pathlib import Path
import os
for k in ('OPENBLAS','OMP','MKL','NUMEXPR','VECLIB'):
    os.environ[k+'_NUM_THREADS' if k!='VECLIB' else 'VECLIB_MAXIMUM_THREADS']='1'
import json, hashlib, re
import pyarrow as pa
import pyarrow.parquet as pq
pa.set_cpu_count(1)
pa.set_io_thread_count(1)
import pandas as pd
import numpy as np
D=Path('tmle/tests/canonical/msm_cumulative_bound')
P=Path('plans/rows/X338')
E=Path('tmle/docs/technical-reference/method-evidence')
manifest=json.loads((D/'manifest.json').read_text())
conf=manifest['configuration']
streams=conf['streams']
def csv(name,d=D):
    return pd.read_csv(d/(name+'.csv'),float_precision='round_trip')
def batches(cols=None):
    # The file interleaves arms and stores streams contiguously.
    p=pq.ParquetFile(D/'property-replicates.parquet')
    it=p.iter_batches(4000,columns=cols,use_threads=False)
    current=None
    for k,spec in streams.items():
        n=2*(spec['draws']-(21 if k=='Rare' else 0))
        chunks=[]
        while n:
            if current is None: current=next(it)
            take=min(n,len(current))
            chunks.append(current.slice(0,take))
            current=current.slice(take) if take<len(current) else None
            n-=take
        f=pa.Table.from_batches(chunks).to_pandas(use_threads=False)
        assert set(f.cell)=={k+'__bounded',k+'__open'},(k,f.cell.unique())
        yield k,f
        del f,chunks
    assert current is None and next(it,None) is None
if __name__=='__main__':
    print(manifest.keys())
    for k,f in batches(['cell','record_status','record_before','record_shown','record_clipped','record_prefix_clipped','record_eligible','record_zeros','record_converged','record_warned','record_followers','record_ratio','record_reach']):
        for arm,g in f.groupby('cell'):
            show=g[g.record_shown==1]
            print(arm,'before',g.record_before.value_counts().to_dict(),'clipped',sum(g.record_clipped>0),'prefix',sum(g.record_prefix_clipped>0),'zeros',sum(g.record_zeros>0),'not converged',sum(g.record_converged==0),'shown warned',sum(show.record_warned>0))
            if k in ('Rare','C1','C2','I8') and arm.endswith('bounded'):
                print(show[['record_ratio','record_reach','record_followers']].agg(['min','median','max']))
