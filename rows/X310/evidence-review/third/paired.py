"""Run in tmle. Pass 3000 for a full re-fit, or a smaller number for a prefix check."""
from pathlib import Path
import sys,time,contextlib,json
import numpy as np
import pyarrow as pa,pyarrow.parquet as pq,pyarrow.compute as pc
pa.set_cpu_count(1)
base=Path(__file__).parent
root=Path('tests/canonical/two_fold/round-1')
names=json.loads((root/'reading.json').read_text())['cells']['blip:cs']['estimands']
N=int(sys.argv[1])
ks=(2,5,10)
q={k:np.full((3000,5 if k==2 else 1,5),np.nan) for k in ks}
seen={k:np.zeros(x.shape,np.int8) for k,x in q.items()}
new={k:np.full_like(x,np.nan) for k,x in q.items()}
def summarize(n):
    print('draws',n)
    count=0
    for k in ks:
        a,b=q[k][:n],new[k][:n]
        spike=b>10*np.nanmedian(b,axis=(0,1))
        count+=int(spike.any(2).sum())
        print(k,'paired',np.isfinite(a*b).sum(),'median ratio',np.nanmedian(b/a),'extremes',spike.sum(),spike.any(2).sum())
    print('split count',count,7*n)
with (base/'paired.txt').open('w',encoding='utf8',newline='\n',buffering=1) as out,contextlib.redirect_stdout(out):
    f=pq.ParquetFile(root/'rows/blip-cs-estimates.parquet')
    print(f.schema.names,names)
    for batch in f.iter_batches(8192,columns=['stream','draw','folds','split','estimand','se'],use_threads=False):
        z=batch.filter(pc.and_(pc.equal(batch['stream'],'gated'),pc.less(batch['draw'],3000)))
        for _,i,k,s,e,v in zip(*(x.to_pylist() for x in z.columns)):
            j=names.index(e)
            q[k][i,s,j]=v
            seen[k][i,s,j]+=1
    for k,a in q.items():
        assert (seen[k]==1).all()
        print('stored',k,a.shape,'shown',np.isfinite(a).sum(),'spikes',np.sum((a>10*np.nanmedian(a,axis=(0,1))).any(2)))
    from tests.studies import two_fold_run as run
    store=base/'paired.jsonl'
    done=set()
    if store.exists():
        for line in store.read_text().splitlines():
            i,rows=json.loads(line)
            for k,s,j,v in rows:new[k][i,s,j]=v
            done.add(i)
    start=time.perf_counter()
    with store.open('a',newline='\n') as h:
        for i in range(N):
            if i in done:continue
            rows=[]
            for row in run.draw_rows('gated','blip:cs',i,ks):
                k,s,j,v=row['folds'],row['split'],names.index(row['estimand']),row['se']
                new[k][i,s,j]=v
                rows.append([k,s,j,v if np.isfinite(v) else None])
            assert len(rows)==35
            print(json.dumps([i,rows]),file=h,flush=True)
            if i in (0,9) or (i+1)%50==0:print('elapsed',i+1,time.perf_counter()-start)
    summarize(N)
