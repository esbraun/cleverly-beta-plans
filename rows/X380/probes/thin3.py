"""Stream the two complete property tables, then refit paired draws."""
import sys,time,importlib
from pathlib import Path
from collections import Counter,defaultdict
import pyarrow as pa
import pyarrow.parquet as pq
import numpy as np
import guard as G
pa.set_cpu_count(1)
pa.set_io_thread_count(1)
study=['projection_thin_cells','replicate_thin_projections'][int(sys.argv[1])]
S=importlib.import_module('tests.studies.'+study)
base=Path(S.__file__).parents[1]/'canonical'/study
arrays=defaultdict(list)
tot=Counter()
start=time.process_time()
for path in sorted(base.glob('property*.parquet')):
    for batch in pq.ParquetFile(path).iter_batches(columns=['cell','role','replicate','std_error'],use_threads=False):
        df=batch.to_pandas(use_threads=False)
        for (key,role),d in df.groupby(['cell','role']):
            cell,target,method=key.split('__')
            tot['rows']+=len(d)
            if method in ('corrected','first_order') and target!='joint':
                arrays[cell,target,method].append(d[['replicate','std_error']].to_numpy())
                if method=='corrected': tot[role]+=len(d)
print(study,tot,round(time.process_time()-start,2),flush=True)
def get(k):
    a=np.concatenate(arrays[k])
    a=a[np.argsort(a[:,0])]
    assert np.array_equal(a[:,0],np.arange(len(a)))
    return a[:,1]
total=Counter()
samples={}
check={}
for name in S.CELLS:
    peak,ratio=(0,-1),(0,-1)
    tail=set()
    for key in list(arrays):
        c,t,m=key
        if c!=name or m!='corrected':continue
        v=get(key)
        z=v/np.median(v)
        total['scalar']+=len(v)
        total['>10']+=int(sum(z>10))
        total['>30']+=int(sum(z>30))
        tail.update(np.flatnonzero(z>10).tolist())
        peak=max(peak,(float(z.max()),int(z.argmax())))
        if (c,t,'first_order') in arrays:
            w=get((c,t,'first_order'))
            r=v/w
            ratio=max(ratio,(float(r.max()),int(r.argmax())))
            tail.update(np.flatnonzero(r>np.sqrt(G.K)).tolist())
            total['paired']+=len(v)
            total['>sqrtK']+=int(sum(r>np.sqrt(G.K)))
    total['fits']+=S.CELLS[name].kept
    samples[name]=sorted(set(range(12))|{peak[1],ratio[1]}-{-1})
    if 'tail' in sys.argv:
        samples[name]=sorted(tail)
    check[name]={(i,t):a[i] for c,t,m in arrays if c==name and m=='corrected'
                 for a in [get((c,t,m))] for i in samples[name] if i<len(a)}
    print('scan',name,S.CELLS[name].kept,peak,ratio,flush=True)
print(total,flush=True)
arrays.clear()
weights=[]
def monitor(pieces,jacobian,n,**kw):
    y=G.REAL(pieces,jacobian,n,**kw)
    x=G.L.first_order_curve(pieces,jacobian,n,kw.get('fixed'))
    weights.append(G.stats(y,x,kw)[3])
    return y
G.install(monitor)
allrows=Counter()
for name,draws in samples.items():
    if not draws: continue
    c=S.CELLS[name]
    cnt=Counter()
    for i in draws:
        weights.clear()
        rngs=lambda a:S.sample_rng(name,i,a)
        start=time.process_time()
        y=S.kept_fit(c,rngs)
        cnt['seconds']+=time.process_time()-start
        cnt['fits']+=1
        cnt['reached']+=int(bool(weights))
        hit=min(weights,default=1)<1
        cnt['acts']+=int(hit)
        if hit:
            print('hit',name,i,min(weights),flush=True)
            G.install()
            z=S.kept_fit(c,rngs)
            G.install(monitor)
            cnt['different_attempt']+=int(y.attempts!=z.attempts)
        else:z=y
        for (j,t),v in check[name].items():
            if i!=j: continue
            s=y.readings[t,'corrected']['std_error']
            w=z.readings[t,'corrected']['std_error']
            cnt['scalar']+=1
            cnt['matches']+=int(np.isclose(s,v,rtol=1e-6,atol=1e-10))
            cnt['moves']+=int(abs(w/s-1)>1e-9)
            if abs(w/s-1)>1e-9:print('change',name,i,t,v,s,w,flush=True)
            if not np.isclose(s,v,rtol=1e-6,atol=1e-10):print('drift',name,i,t,v,s,flush=True)
    print(name,cnt,flush=True)
    allrows.update(cnt)
print('sample',allrows,flush=True)
