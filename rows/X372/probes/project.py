from guard import *
import pandas as pd
import sys
from pathlib import Path
from time import process_time
from tests.studies import working_model_few_events as w
from tests.studies.working_model_few_events_properties import _rule_fit
keys = ('hazard_dose','hazard_causes','loss_nodes')
N = 240

def pair(i,root):
    rows=[]
    for j,key in enumerate(keys):
        for side,walk in enumerate((h.walk_curve,fixed)):
            def rng(a):
                return np.random.default_rng([root,372,j,i,a,11])
            with patch.object(h,'walk_curve',walk):
                for row in _rule_fit((key,i,N,root),rng):
                    rows.append(dict(row,side=side))
    return pd.DataFrame(rows)

def metric(g,x):
    if g in (w.SILENT,w.VARIES):
        return w.decisions(x,g).mean()
    if g=='classes':
        counts=[len(w.decisions(x,c)) for c in w.CLASSES]
        return min(counts[0],counts[-1])/sum(counts)
    if g=='loss':
        return x.withheld.mean()
    return x['bystander_today' if g=='bystander' else 'covered'].mean()

def project(df):
    gates=pd.read_csv('tmle/tests/canonical/working_model_few_events/gates.csv')
    for r in gates.itertuples():
        key=r.cell.split('__')[0]
        if key not in keys:
            continue
        cell=w.CELLS[key]
        x=df[df.cell==r.cell.replace('__kept','__today') if r.gate=='loss' else df.cell==r.cell]
        assert len(x)==2*len(df.replicate.unique())
        a,b=[metric(r.gate,x[x.side==s]) for s in (0,1)]
        assert np.isfinite(a+b)
        v=np.clip(r.value+b-a,0,1)
        n={w.SILENT:cell.silent_sample,w.VARIES:cell.varies_sample,
           'bystander':cell.replicates,'loss':w.LOSS_SAMPLE}.get(r.gate,w.SAMPLE)
        ok=r.limit_low<=v<=r.limit_high if r.gate=='classes' else w._share_gate(
            r.gate,r.cell,np.arange(n)<round(v*n),n,(r.limit_low,r.limit_high))[-1]
        print(r.cell,r.gate,round(b-a,5),round(v,5),ok)

if __name__=='__main__':
    start=process_time()
    mode=sys.argv[1]
    if mode=='smoke':
        df=pd.concat([pair(i,372889017) for i in range(3)])
        print(len(df),round(process_time()-start,2))
        project(df)
    elif mode=='merge':
        project(pd.concat([pd.read_csv(f'{i}.csv') for i in range(N)]))
    else:
        shard=int(mode)
        assert 1<=shard<=3
        for i in range(shard-1,N,3):
            out=Path(f'{i}.csv')
            if not out.exists():
                pair(i,372889016).to_csv('part.tmp',index=False)
                Path('part.tmp').replace(out)
            print(i,flush=True)
