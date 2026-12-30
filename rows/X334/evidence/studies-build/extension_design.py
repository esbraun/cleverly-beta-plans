"""Batch x334_design by outer simulation, preserving common inner streams."""
import inspect,sys
from pathlib import Path
import pandas as pd
import numpy as np
from tests.studies import x334_design as d
from threadpoolctl import threadpool_limits

threadpool_limits(1)
E=Path(__file__).resolve().parent
work=Path('../scratch/extension-design')
work.mkdir(exist_ok=True)
source=inspect.getsource(d)
original=d.inputs
sizes={}
def inputs(directory,label,count):
    if label in sizes:
        count=sizes[label]
        directory=work
    return original(directory,label,count)

def indices(label,draws,n):
    rng=np.random.default_rng(np.random.SeedSequence([33419401,*label.encode()]))
    for j in range(offset//batch+1):
        ix=rng.integers(draws,size=(batch,n))
    return ix

# Replace only fixed auxiliary draw dimensions (parts still read 200).
for fun,key in [(d.hazard,'spec.key'),(d.add_rates,'key')]:
    src=inspect.getsource(fun).replace('range(200)',f'range(sizes[{key}])')
    src=src.replace(f'indices({key}, 200,',f'indices({key}, sizes[{key}],')
    src=src.replace("sizes[","pilot_sizes[")
    exec('from __future__ import annotations\n'+src,d.__dict__)
d.pilot_sizes=sizes
d.inputs=inputs
d.indices=indices

def step(spec,mode):
    k=spec.label
    if spec.study==d.c.STUDY.slug:
        return d.correlated(k,inputs(E,k,1000))
    if spec.study==d.h.STUDY.slug:
        return d.hazard(spec,E,work)
    return d.policy(spec,E,work)

def compute(mode):
    global offset,batch
    if mode=='joined':
        assert (E/'extension-comparison.csv').exists()
        for p in work.glob('*.parquet'):
            sizes[p.stem]=pd.read_parquet(p,columns=['rep']).rep.nunique()
    for slug in d.RECORDS:
        parts=[]
        for s in d.cells(slug):
            if 'boundar' in s.label:
                continue
            mutable=s.family in ('root_n_and_efficiency','double_robustness') or s.label in ('thin_tilt','rare_tilt')
            if mode=='fixed' and mutable:
                continue
            batch=200 if s.count>=10000 else 400
            blocks=[]
            for offset in range(0,2000,batch):
                tag=str(sizes.get(s.key,sizes.get(s.label,0))) if mutable else 'fixed'
                path=work/f'{slug}-{s.key}-{tag}-{offset}.pkl'
                if not path.exists():
                    data=step(s,mode)
                    assert data is not None,s.key
                    df=pd.DataFrame({s.key+'/'+k:v for k,v in data.items()},index=range(batch))
                    tmp=path.with_suffix('.tmp')
                    df.to_pickle(tmp)
                    tmp.replace(path)
                blocks.append(pd.read_pickle(path))
            parts.append(pd.concat(blocks,ignore_index=True))
            print(s.key,flush=True)
        if mode=='fixed':
            continue
        df=pd.concat(parts,axis=1)
        if slug==d.h.STUDY.slug:
            batch=400
            rates=[]
            for offset in range(0,2000,batch):
                path=work/('rates-'+str(offset)+'-'+'-'.join(str(sizes[k]) for k in sorted(sizes) if k.startswith('root'))+'.csv')
                if not path.exists():
                    v={}
                    d.add_rates(v,E)
                    pd.DataFrame(v).to_csv(path,index=False)
                rates.append(pd.read_csv(path))
            df=pd.concat([df,pd.concat(rates,ignore_index=True)],axis=1)
        df=df[[k for k in df if '/_' not in k]].astype(bool)
        df['joint' if slug!=d.m.STUDY.slug else 'eligible_joint']=df.all(axis=1)
        df.to_parquet(E/f'extension-pass-{slug}.parquet',index=False)
        a=df.mean().rename('probability').rename_axis('gate').reset_index()
        a['failures']=2000-df.sum().to_numpy()
        old=pd.read_csv(E/f'chance-{slug}.csv').set_index('gate').probability
        a['before']=a.gate.map(old)
        a.to_csv(E/f'extension-chance-{slug}.csv',index=False,lineterminator='\n')
        print(a[a.probability<.99].to_string(index=False),flush=True)
if __name__=='__main__':
    compute(sys.argv[1])
